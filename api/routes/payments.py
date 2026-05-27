"""Payment endpoints."""
from __future__ import annotations
import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from api.events.publisher import publish_event
from api.models.claim import Claim
from api.models.payment import Payment
from api.routes.deps import get_db
from api.schemas.payment import PaymentCreateRequest, PaymentResponse
from api.security.agent_only import agent_only
from api.security.agent_types import AgentType
from api.middleware.tenant import get_current_tenant_id, require_same_tenant

router = APIRouter(prefix="/api/payments", tags=["payments"])
async def _get_payment(session: AsyncSession, payment_id: uuid.UUID) -> Payment:
    payment = await session.get(Payment, payment_id)
    if payment is None: raise HTTPException(status_code=404, detail={"error":"not_found","detail":"Payment not found"})
    require_same_tenant(getattr(payment, "tenant_id", None))
    return payment

@router.get("", response_model=list[PaymentResponse], summary="List payments")
async def list_payments(page: int = Query(1, ge=1), page_size: int = Query(50, ge=1, le=500), status_filter: str | None = Query(None, alias="status"), claim_id: uuid.UUID | None = None, session: AsyncSession = Depends(get_db)) -> list[Payment]:
    stmt = select(Payment).where(Payment.tenant_id == get_current_tenant_id())
    if status_filter: stmt = stmt.where(Payment.status == status_filter)
    if claim_id: stmt = stmt.where(Payment.claim_id == claim_id)
    return list((await session.scalars(stmt.offset((page-1)*page_size).limit(page_size))).all())

@router.post("", response_model=PaymentResponse, status_code=201, summary="Create payment")
@agent_only(agent_types=[AgentType.COPILOT, AgentType.FOUNDRY], require_scopes=["payment:initiate"])
async def create_payment(request: Request, payload: PaymentCreateRequest, session: AsyncSession = Depends(get_db)) -> Payment:
    claim = await session.get(Claim, payload.claim_id)
    if claim is None or getattr(claim, "tenant_id", None) != get_current_tenant_id(): raise HTTPException(status_code=404, detail="Claim not found")
    if claim.decision != "approved" and claim.status != "approved": raise HTTPException(status_code=409, detail="Claim must be approved before payment")
    payment = Payment(tenant_id=get_current_tenant_id(), claim_id=claim.id, transaction_id=f"PAY-{uuid.uuid4().hex[:12].upper()}", claim_number=claim.claim_number, domain=claim.domain, amount=payload.amount, currency=payload.currency, method=payload.method, status="pending", initiated_at=datetime.now(timezone.utc), payload=payload.payload)
    session.add(payment); await session.commit(); await session.refresh(payment); await publish_event("PaymentInitiated", {"payment_id": str(payment.id), "claim_id": str(claim.id), "amount": str(payment.amount)}); return payment

@router.get("/{payment_id}", response_model=PaymentResponse, summary="Get payment")
async def get_payment(payment_id: uuid.UUID, session: AsyncSession = Depends(get_db)) -> Payment:
    return await _get_payment(session, payment_id)

@router.post("/{payment_id}/confirm", response_model=PaymentResponse, summary="Confirm a payment")
@agent_only(agent_types=[AgentType.COPILOT, AgentType.FOUNDRY], require_scopes=["payment:initiate"])
async def confirm_payment(request: Request, payment_id: uuid.UUID, session: AsyncSession = Depends(get_db)) -> Payment:
    p = await _get_payment(session, payment_id); p.status = "settled"; p.confirmed_at = datetime.now(timezone.utc); await session.commit(); await session.refresh(p); await publish_event("PaymentSettled", {"payment_id": str(p.id), "claim_id": str(p.claim_id), "amount": str(p.amount)}); return p

@router.post("/{payment_id}/reverse", response_model=PaymentResponse, summary="Reverse a payment")
@agent_only(agent_types=[AgentType.COPILOT, AgentType.FOUNDRY], require_scopes=["payment:initiate"])
async def reverse_payment(request: Request, payment_id: uuid.UUID, payload: dict | None = None, session: AsyncSession = Depends(get_db)) -> Payment:
    p = await _get_payment(session, payment_id); p.status = "reversed"; p.reversed_at = datetime.now(timezone.utc); p.payload = {**(p.payload or {}), "reversal_reason": (payload or {}).get("reason", "not specified")}; await session.commit(); await session.refresh(p); return p

@router.get("/{payment_id}/audit", summary="Payment audit trail")
async def payment_audit(payment_id: uuid.UUID, session: AsyncSession = Depends(get_db)) -> dict:
    p = await _get_payment(session, payment_id); return {"items":[{"type":"created", "at": p.created_at.isoformat()}, {"type":p.status, "at": (p.confirmed_at or p.reversed_at or p.updated_at).isoformat()}], "payment_id": str(p.id)}

@router.post("/batch-submit", summary="Batch submit approved claims for payment")
async def batch_submit(payload: dict, session: AsyncSession = Depends(get_db)) -> dict:
    created = 0
    for cid in payload.get("claim_ids", []):
        claim = await session.get(Claim, uuid.UUID(str(cid)))
        if claim and claim.decision == "approved":
            session.add(Payment(tenant_id=get_current_tenant_id(), claim_id=claim.id, transaction_id=f"PAY-{uuid.uuid4().hex[:12].upper()}", claim_number=claim.claim_number, domain=claim.domain, amount=claim.approved_amount or claim.claimed_amount or 0, currency="USD", status="pending")); created += 1
    await session.commit(); return {"created": created}
