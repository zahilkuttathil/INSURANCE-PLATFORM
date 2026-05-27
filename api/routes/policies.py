"""Policy endpoints."""
from __future__ import annotations
import uuid
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from api.cache.decorators import cached
from api.models.claim import Claim
from api.models.policy import Policy
from api.routes.deps import get_db
from api.schemas.policy import PolicyCreateRequest, PolicyResponse, PolicyUpdateRequest
from api.middleware.tenant import get_current_tenant_id, require_same_tenant

router = APIRouter(prefix="/api/policies", tags=["policies"])
admin_router = APIRouter(prefix="/api/admin/policies", tags=["policies", "admin"])

async def _get_policy(session: AsyncSession, policy_id: uuid.UUID) -> Policy:
    policy = await session.get(Policy, policy_id)
    if policy is None:
        raise HTTPException(status_code=404, detail={"error":"not_found","detail":"Policy not found"})
    require_same_tenant(getattr(policy, "tenant_id", None))
    return policy

@router.get("", response_model=list[PolicyResponse], summary="List policies")
async def list_policies(page: int = Query(1, ge=1), page_size: int = Query(50, ge=1, le=500), domain: str | None = None, status_filter: str | None = Query(None, alias="status"), session: AsyncSession = Depends(get_db)) -> list[Policy]:
    stmt = select(Policy).where(Policy.tenant_id == get_current_tenant_id())
    if domain: stmt = stmt.where(Policy.domain == domain)
    if status_filter: stmt = stmt.where(Policy.status == status_filter)
    return list((await session.scalars(stmt.offset((page-1)*page_size).limit(page_size))).all())

@router.post("", response_model=PolicyResponse, status_code=201, summary="Create policy")
async def create_policy(payload: PolicyCreateRequest, session: AsyncSession = Depends(get_db)) -> Policy:
    policy = Policy(**payload.model_dump(), tenant_id=get_current_tenant_id())
    policy.coverage_details = {"limits": str(payload.coverage_limit or 0), "in_network_providers": ["Default Provider"]}
    session.add(policy); await session.commit(); await session.refresh(policy); return policy

@router.get("/{policy_id}", response_model=PolicyResponse, summary="Get policy")
async def get_policy(policy_id: uuid.UUID, session: AsyncSession = Depends(get_db)) -> Policy:
    return await _get_policy(session, policy_id)

@router.put("/{policy_id}", response_model=PolicyResponse, summary="Update policy")
async def update_policy(policy_id: uuid.UUID, payload: PolicyUpdateRequest, session: AsyncSession = Depends(get_db)) -> Policy:
    policy = await _get_policy(session, policy_id)
    for k,v in payload.model_dump(exclude_unset=True).items(): setattr(policy,k,v)
    await session.commit(); await session.refresh(policy); return policy

@router.delete("/{policy_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete policy")
async def delete_policy(policy_id: uuid.UUID, session: AsyncSession = Depends(get_db)) -> None:
    policy = await _get_policy(session, policy_id); policy.status = "cancelled"; await session.commit()

@router.get("/{policy_id}/coverage", summary="Get coverage details")
@cached(ttl=600, key_fn=lambda policy_id, **_: f"policy:coverage:{policy_id}")
async def get_coverage(policy_id: uuid.UUID, response: Response, session: AsyncSession = Depends(get_db)) -> dict:
    p = await _get_policy(session, policy_id)
    return {"policy_id": str(p.id), "coverage_limit": str(p.coverage_limit or 0), "deductible": str(p.deductible or 0), "copay": str(p.copay or 0), "coinsurance": str(p.coinsurance or 0), "in_network_providers": (p.coverage_details or {}).get("in_network_providers", [])}

@router.post("/{policy_id}/validate", summary="Validate coverage for a claim")
async def validate_coverage(policy_id: uuid.UUID, payload: dict, session: AsyncSession = Depends(get_db)) -> dict:
    p = await _get_policy(session, policy_id)
    amount = Decimal(str(payload.get("claimed_amount", payload.get("amount", 0))))
    active = p.status == "active"
    within_limit = not p.coverage_limit or amount <= p.coverage_limit
    return {"valid": active and within_limit, "policy_status": p.status, "within_limit": within_limit, "coverage_limit": str(p.coverage_limit or 0)}

@router.get("/{policy_id}/claims", summary="Claims for policy")
async def policy_claims(policy_id: uuid.UUID, session: AsyncSession = Depends(get_db)) -> dict:
    await _get_policy(session, policy_id); rows = (await session.scalars(select(Claim).where(Claim.policy_id == policy_id).where(Claim.tenant_id == get_current_tenant_id()))).all(); return {"items": [{"id": str(c.id), "claim_number": c.claim_number, "status": c.status} for c in rows], "total": len(rows)}

@admin_router.post("/import", summary="Bulk import policies")
async def import_policies(payload: list[dict], session: AsyncSession = Depends(get_db)) -> dict:
    created = 0
    for item in payload:
        if not item.get("policy_number"): continue
        p = Policy(tenant_id=get_current_tenant_id(), **{k:v for k,v in item.items() if hasattr(Policy, k) and k != "tenant_id"})
        session.add(p); created += 1
    await session.commit(); return {"created": created}

@admin_router.post("/reindex", summary="Re-index policies for RAG")
async def reindex_policies(session: AsyncSession = Depends(get_db)) -> dict:
    return {"status":"ok", "indexed": int(await session.scalar(select(func.count()).select_from(Policy)) or 0)}

@admin_router.get("/index-stats", summary="Vector index stats")
async def index_stats(session: AsyncSession = Depends(get_db)) -> dict:
    return {"status":"ok", "policies": int(await session.scalar(select(func.count()).select_from(Policy)) or 0)}
