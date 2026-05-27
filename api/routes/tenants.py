"""Tenant administration API."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from api.audit.logger import write_audit_log
from api.middleware.tenant import SUSPENDED_TENANTS
from api.models.claim import Claim
from api.models.payment import Payment
from api.models.policy import Policy
from api.models.tenant import Tenant
from api.portal.quotas import quota_for_plan
from api.routes.deps import get_db

router = APIRouter(prefix="/api/admin/tenants", tags=["admin", "tenants"])


async def _get_tenant(session: AsyncSession, tenant_id: str) -> Tenant:
    row = await session.scalar(select(Tenant).where(Tenant.tenant_key == tenant_id))
    if row is None:
        raise HTTPException(status_code=404, detail="Tenant not found")
    return row


@router.post("", status_code=status.HTTP_201_CREATED, summary="Onboard tenant")
async def onboard_tenant(payload: dict, session: AsyncSession = Depends(get_db)) -> dict:
    key = payload.get("tenant_id") or payload.get("tenant_key") or payload.get("id")
    if not key:
        raise HTTPException(status_code=422, detail="tenant_id is required")
    script = Path("infra/onboard-tenant.ps1")
    status_detail = "stubbed" if not script.exists() else "script-present"
    tenant = Tenant(tenant_key=str(key), name=payload.get("name", str(key)), plan_tier=payload.get("plan_tier", "Trial"), limits=payload.get("limits") or quota_for_plan(payload.get("plan_tier", "Trial")), metadata_={"onboard": status_detail})
    session.add(tenant)
    await write_audit_log(session, actor="admin", action="post", resource_type="tenants", resource_id=key, after=payload)
    await session.commit(); await session.refresh(tenant)
    return {"id": tenant.tenant_key, "name": tenant.name, "plan_tier": tenant.plan_tier, "status": tenant.status, "onboarding": status_detail}


@router.get("", summary="List tenants")
async def list_tenants(session: AsyncSession = Depends(get_db)) -> dict:
    rows = (await session.scalars(select(Tenant).order_by(Tenant.created_at.desc()))).all()
    return {"items": [{"id": r.tenant_key, "name": r.name, "plan_tier": r.plan_tier, "status": r.status, "suspended": r.suspended} for r in rows], "total": len(rows)}


@router.get("/{tenant_id}", summary="Get tenant detail and usage")
async def tenant_detail(tenant_id: str, session: AsyncSession = Depends(get_db)) -> dict:
    tenant = await _get_tenant(session, tenant_id)
    usage = {
        "claims": int(await session.scalar(select(func.count()).select_from(Claim).where(Claim.tenant_id == tenant_id)) or 0),
        "policies": int(await session.scalar(select(func.count()).select_from(Policy).where(Policy.tenant_id == tenant_id)) or 0),
        "payments": int(await session.scalar(select(func.count()).select_from(Payment).where(Payment.tenant_id == tenant_id)) or 0),
    }
    return {"id": tenant.tenant_key, "name": tenant.name, "plan_tier": tenant.plan_tier, "limits": tenant.limits, "status": tenant.status, "suspended": tenant.suspended, "usage": usage}


@router.put("/{tenant_id}", summary="Update tenant plan and limits")
async def update_tenant(tenant_id: str, payload: dict, session: AsyncSession = Depends(get_db)) -> dict:
    tenant = await _get_tenant(session, tenant_id)
    if "plan_tier" in payload:
        tenant.plan_tier = payload["plan_tier"]
        tenant.limits = payload.get("limits") or quota_for_plan(tenant.plan_tier)
    if "limits" in payload:
        tenant.limits = payload["limits"]
    await write_audit_log(session, actor="admin", action="put", resource_type="tenants", resource_id=tenant_id, after=payload)
    await session.commit(); await session.refresh(tenant)
    return {"id": tenant.tenant_key, "plan_tier": tenant.plan_tier, "limits": tenant.limits}


@router.delete("/{tenant_id}", summary="Offboard tenant with GDPR export and purge grace period")
async def offboard_tenant(tenant_id: str, session: AsyncSession = Depends(get_db)) -> dict:
    tenant = await _get_tenant(session, tenant_id)
    tenant.status = "offboarding"
    tenant.gdpr_export_path = f"exports/gdpr/{tenant_id}-{datetime.now(timezone.utc).date()}.json"
    tenant.purge_after = datetime.now(timezone.utc) + timedelta(days=30)
    await write_audit_log(session, actor="admin", action="delete", resource_type="tenants", resource_id=tenant_id, after={"purge_after": tenant.purge_after.isoformat()})
    await session.commit()
    return {"id": tenant_id, "status": tenant.status, "gdpr_export_path": tenant.gdpr_export_path, "purge_after": tenant.purge_after.isoformat()}


@router.post("/{tenant_id}/suspend", summary="Soft suspend tenant")
async def suspend_tenant(tenant_id: str, session: AsyncSession = Depends(get_db)) -> dict:
    tenant = await _get_tenant(session, tenant_id)
    tenant.suspended = True; tenant.status = "suspended"
    SUSPENDED_TENANTS.add(tenant_id)
    await write_audit_log(session, actor="admin", action="post", resource_type="tenants", resource_id=tenant_id, after={"suspended": True})
    await session.commit()
    return {"id": tenant_id, "status": "suspended"}
