"""Bulk operation endpoints."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from api.jobs.queue import enqueue_job, get_job
from api.middleware.tenant import get_current_tenant_id
from api.models.claim import Claim
from api.models.payment import Payment
from api.routes.deps import get_db
from api.security.agent_only import agent_only
from api.security.agent_types import AgentType

router = APIRouter(tags=["bulk"])


@router.post("/api/claims/bulk", summary="Create claims in bulk")
async def bulk_claims(payload: list[dict], session: AsyncSession = Depends(get_db)) -> dict:
    if len(payload) > 100:
        raise HTTPException(status_code=422, detail="Bulk claim batches are limited to 100")
    results = []
    tenant_id = get_current_tenant_id()
    for idx, item in enumerate(payload):
        try:
            if not item.get("claim_number"):
                raise ValueError("claim_number is required")
            claim = Claim(tenant_id=tenant_id, claim_number=item["claim_number"], domain=item.get("domain", "medical_professional"), transaction_id=item.get("transaction_id"), claimed_amount=item.get("claimed_amount"), status="received", raw_extract_snapshot=item)
            session.add(claim); await session.flush()
            results.append({"index": idx, "success": True, "claim_id": str(claim.id), "claim_number": claim.claim_number})
        except Exception as exc:
            results.append({"index": idx, "success": False, "error": str(exc)})
    await session.commit()
    return {"results": results, "created": sum(1 for r in results if r["success"]), "failed": sum(1 for r in results if not r["success"])}


@router.post("/api/payments/bulk", summary="Initiate payments in bulk")
@agent_only(agent_types=[AgentType.COPILOT, AgentType.FOUNDRY], require_scopes=["payment:initiate"])
async def bulk_payments(request: Request, payload: list[dict], session: AsyncSession = Depends(get_db)) -> dict:
    if len(payload) > 100:
        raise HTTPException(status_code=422, detail="Bulk payment batches are limited to 100")
    results = []
    tenant_id = get_current_tenant_id()
    for idx, item in enumerate(payload):
        try:
            claim = await session.get(Claim, uuid.UUID(str(item["claim_id"])))
            if not claim or claim.tenant_id != tenant_id:
                raise ValueError("claim not found")
            payment = Payment(tenant_id=tenant_id, claim_id=claim.id, transaction_id=f"PAY-{uuid.uuid4().hex[:12].upper()}", claim_number=claim.claim_number, domain=claim.domain, amount=item.get("amount") or claim.approved_amount or claim.claimed_amount or 0, currency=item.get("currency", "USD"), method=item.get("method", "ach"), status="pending", initiated_at=datetime.now(timezone.utc), payload=item)
            session.add(payment); await session.flush()
            results.append({"index": idx, "success": True, "payment_id": str(payment.id)})
        except Exception as exc:
            results.append({"index": idx, "success": False, "error": str(exc)})
    await session.commit()
    return {"results": results, "created": sum(1 for r in results if r["success"])}


@router.post("/api/admin/bulk-export", status_code=status.HTTP_202_ACCEPTED, summary="Start async bulk export")
async def bulk_export(payload: dict, session: AsyncSession = Depends(get_db)) -> dict:
    job = await enqueue_job(session, "export", payload)
    return {"job_id": str(job.id), "status": job.status}


@router.get("/api/admin/jobs/{job_id}", summary="Poll async job status")
async def poll_job(job_id: str, session: AsyncSession = Depends(get_db)) -> dict:
    job = await get_job(session, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return {"id": str(job.id), "type": job.type, "status": job.status, "progress": job.progress, "result": job.result, "error": job.error}
