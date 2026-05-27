"""Claims endpoints."""
from __future__ import annotations
import hashlib
import uuid
from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Any
from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, Request, UploadFile, status
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from api.models.claim import Claim
from api.models.claim_document import ClaimDocument
from api.models.claim_line_item import ClaimLineItem
from api.models.document_needs_attention import DocumentNeedsAttention
from api.models.payment import Payment
from api.models.rule_execution import RuleExecution
from api.events.publisher import publish_event
from api.orchestrator import ClaimOrchestrator
from api.routes.deps import get_db
from api.security.agent_only import verify_agent_identity
from api.storage import BlobClientProtocol, get_blob_client
from api.schemas.claim import ClaimCreateRequest, ClaimDecisionRequest, ClaimListResponse, ClaimResponse, ClaimUpdateRequest
from api.schemas.payment import PaymentCreateRequest, PaymentResponse
from api.security.agent_only import agent_only
from api.security.agent_types import AgentType
from api.services.rules_runner import run_rules_for_claim
from api.middleware.tenant import get_current_tenant_id, require_same_tenant

router = APIRouter(prefix="/api/claims", tags=["claims"])

def _not_found() -> HTTPException:
    return HTTPException(status_code=404, detail={"error": "not_found", "detail": "Claim not found"})

async def _get_claim(session: AsyncSession, claim_id: uuid.UUID) -> Claim:
    claim = await session.get(Claim, claim_id)
    if claim is None:
        raise _not_found()
    require_same_tenant(getattr(claim, "tenant_id", None))
    return claim

def _claim_payload(claim: Claim, line_items: list[ClaimLineItem] | None = None, docs: list[ClaimDocument] | None = None, history: list[RuleExecution] | None = None) -> dict[str, Any]:
    data = {k: getattr(claim, k) for k in ("id","claim_number","domain","transaction_id","policy_id","customer_id","claimed_amount","service_date","received_date","provider_name","provider_npi","status","decision","decision_reason","confidence_score","approved_amount","paid_amount","created_at","updated_at")}
    data["line_items"] = [{"id": str(x.id), "line_number": x.line_number, "code_system": x.code_system, "code": x.code, "description": x.description, "billed_amount": str(x.billed_amount) if x.billed_amount is not None else None} for x in (line_items or [])]
    data["documents"] = [{"id": str(x.id), "document_type": x.document_type, "file_name": x.file_name, "blob_url": x.blob_url, "blob_path": x.blob_path, "content_type": x.content_type or x.mime_type, "sha256": x.sha256, "size_bytes": x.size_bytes, "signed_url": (x.blob_url or f"https://blob.local/{x.id}?sig=dev")} for x in (docs or [])]
    data["decision_history"] = [{"id": str(x.id), "outcome": x.outcome, "message": x.message, "created_at": x.created_at.isoformat()} for x in (history or [])]
    return data

@router.get("", response_model=ClaimListResponse, summary="List claims")
async def list_claims(offset: int = Query(0, ge=0), limit: int = Query(50, ge=1, le=500), page: int | None = Query(None, ge=1), page_size: int | None = Query(None, ge=1, le=500), status_filter: str | None = Query(None, alias="status"), domain: str | None = None, customer_id: uuid.UUID | None = None, start_date: date | None = None, end_date: date | None = None, session: AsyncSession = Depends(get_db)) -> ClaimListResponse:
    if page is not None:
        limit = page_size or limit; offset = (page - 1) * limit
    stmt = select(Claim)
    count_stmt = select(func.count()).select_from(Claim)
    filters = [Claim.tenant_id == get_current_tenant_id()]
    if status_filter: filters.append(Claim.status == status_filter)
    if domain: filters.append(Claim.domain == domain)
    if customer_id: filters.append(Claim.customer_id == customer_id)
    if start_date: filters.append(Claim.received_date >= start_date)
    if end_date: filters.append(Claim.received_date <= end_date)
    for f in filters:
        stmt = stmt.where(f); count_stmt = count_stmt.where(f)
    claims = (await session.scalars(stmt.order_by(Claim.created_at.desc()).offset(offset).limit(limit))).all()
    total = int(await session.scalar(count_stmt) or 0)
    return ClaimListResponse(items=[_claim_payload(c) for c in claims], total=total, offset=offset, limit=limit)

@router.post("", response_model=ClaimResponse, status_code=status.HTTP_201_CREATED, summary="Create claim")
async def create_claim(payload: ClaimCreateRequest, session: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    if payload.policy_id and not await session.get(__import__('api.models.policy', fromlist=['Policy']).Policy, payload.policy_id):
        raise HTTPException(status_code=422, detail="Policy not found")
    claim = Claim(**payload.model_dump(exclude={"line_items","documents","description","external_ref"}), tenant_id=get_current_tenant_id())
    claim.status = "received"; claim.raw_extract_snapshot = {"description": payload.description}; claim.metadata_ = {"external_ref": payload.external_ref} if payload.external_ref else {}
    session.add(claim); await session.flush()
    for idx, item in enumerate(payload.line_items, start=1):
        session.add(ClaimLineItem(claim_id=claim.id, line_number=int(item.get("line_number", idx)), code_system=item.get("code_system", "cpt"), code=item.get("code", item.get("cpt_code", "99213")), description=item.get("description"), billed_amount=Decimal(str(item.get("billed_amount", payload.claimed_amount or 0))), service_date=payload.service_date))
    for item in payload.documents:
        session.add(ClaimDocument(claim_id=claim.id, document_type=item.get("document_type", "supporting"), file_name=item.get("file_name", "document.txt"), mime_type=item.get("mime_type"), content_type=item.get("mime_type"), blob_url=item.get("blob_url"), blob_path=item.get("blob_path"), extraction_status="registered", extracted_content=item.get("extracted_content")))
    await session.commit(); await session.refresh(claim)
    await publish_event("ClaimCreated", {"claim_id": str(claim.id), "claim_number": claim.claim_number, "status": claim.status})
    return _claim_payload(claim)

@router.get("/search", response_model=ClaimListResponse, summary="Search claims")
async def search_claims(q: str = Query(..., min_length=1), domain: str | None = None, session: AsyncSession = Depends(get_db)) -> ClaimListResponse:
    pattern = f"%{q}%"
    stmt = select(Claim).where(Claim.tenant_id == get_current_tenant_id()).where(or_(Claim.claim_number.ilike(pattern), Claim.provider_name.ilike(pattern), Claim.decision_reason.ilike(pattern)))
    if domain: stmt = stmt.where(Claim.domain == domain)
    claims = (await session.scalars(stmt.limit(50))).all()
    return ClaimListResponse(items=[_claim_payload(c) for c in claims], total=len(claims), offset=0, limit=50)

@router.get("/needs-attention", summary="Claims needing human attention")
async def needs_attention(session: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    rows = (await session.scalars(select(DocumentNeedsAttention).where(DocumentNeedsAttention.status == "open"))).all()
    return {"items": [{"id": str(r.id), "claim_id": str(r.claim_id) if r.claim_id else None, "reason_code": r.reason_code, "severity": r.severity, "status": r.status} for r in rows], "total": len(rows)}

@router.post("/batch-process", summary="Process claims in batch")
async def batch_process(payload: dict, session: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    results = []
    orch = ClaimOrchestrator(session)
    for item in payload.get("claims", []):
        res = await orch.process(item)
        results.append(res.__dict__ | {"claim_id": str(res.claim_id), "payment_id": str(res.payment_id) if res.payment_id else None})
    for cid in payload.get("claim_ids", []):
        claim = await _get_claim(session, uuid.UUID(str(cid)))
        res = await run_rules_for_claim(session, claim)
        results.append({"claim_id": str(claim.id), "decision": res.decision, "status": claim.status})
    return {"processed": len(results), "results": results}

@router.get("/{claim_id}", response_model=ClaimResponse, summary="Get claim by ID")
async def get_claim(claim_id: uuid.UUID, session: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    claim = await _get_claim(session, claim_id)
    lines = (await session.scalars(select(ClaimLineItem).where(ClaimLineItem.claim_id == claim.id))).all()
    docs = (await session.scalars(select(ClaimDocument).where(ClaimDocument.claim_id == claim.id))).all()
    hist = (await session.scalars(select(RuleExecution).where(RuleExecution.claim_id == claim.id))).all()
    return _claim_payload(claim, lines, docs, hist)

@router.put("/{claim_id}", response_model=ClaimResponse, summary="Update claim")
async def update_claim(claim_id: uuid.UUID, payload: ClaimUpdateRequest, session: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    claim = await _get_claim(session, claim_id)
    for key, val in payload.model_dump(exclude_unset=True).items():
        if key in {"notes", "assignee"}:
            claim.metadata_ = {**(claim.metadata_ or {}), key: val}
        else:
            setattr(claim, key, val)
    await session.commit(); await session.refresh(claim)
    return _claim_payload(claim)

@router.delete("/{claim_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Cancel claim")
async def delete_claim(claim_id: uuid.UUID, session: AsyncSession = Depends(get_db)) -> None:
    claim = await _get_claim(session, claim_id); claim.status = "cancelled"; await session.commit()

@router.post("/{claim_id}/adjudicate", response_model=ClaimResponse, summary="Adjudicate claim")
async def adjudicate_claim(claim_id: uuid.UUID, session: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    claim = await _get_claim(session, claim_id); await run_rules_for_claim(session, claim); await publish_event("ClaimAdjudicated", {"claim_id": str(claim.id), "decision": claim.decision, "status": claim.status}); return await get_claim(claim.id, session)

@router.post("/{claim_id}/approve", response_model=ClaimResponse, summary="Approve claim")
@agent_only(agent_types=[AgentType.COPILOT, AgentType.FOUNDRY], require_scopes=["claims:write"])
async def approve_claim(request: Request, claim_id: uuid.UUID, payload: ClaimDecisionRequest, session: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    claim = await _get_claim(session, claim_id); amount = payload.approved_amount or claim.claimed_amount or Decimal("0")
    claim.status = "approved"; claim.decision = "approved"; claim.decision_reason = payload.reason; claim.approved_amount = amount
    payment = Payment(tenant_id=get_current_tenant_id(), claim_id=claim.id, transaction_id=f"PAY-{uuid.uuid4().hex[:12].upper()}", claim_number=claim.claim_number, domain=claim.domain, amount=amount, currency="USD", method="ach", status="pending", initiated_at=datetime.now(timezone.utc), payload={"source":"approve"})
    session.add(payment); await session.commit(); await session.refresh(claim); await publish_event("ClaimApproved", {"claim_id": str(claim.id), "approved_amount": str(amount)}); return _claim_payload(claim)

@router.post("/{claim_id}/deny", response_model=ClaimResponse, summary="Deny claim")
@agent_only(agent_types=[AgentType.COPILOT, AgentType.FOUNDRY], require_scopes=["claims:write"])
async def deny_claim(request: Request, claim_id: uuid.UUID, payload: ClaimDecisionRequest, session: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    claim = await _get_claim(session, claim_id); claim.status = "denied"; claim.decision = "denied"; claim.decision_reason = ",".join(payload.reason_codes) + (": " if payload.reason_codes else "") + payload.reason; claim.approved_amount = Decimal("0"); await session.commit(); await session.refresh(claim); return _claim_payload(claim)

@router.post("/{claim_id}/reopen", response_model=ClaimResponse, summary="Reopen denied claim")
async def reopen_claim(claim_id: uuid.UUID, session: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    claim = await _get_claim(session, claim_id)
    if claim.status != "denied": raise HTTPException(status_code=409, detail="Only denied claims can be reopened")
    claim.status = "reopened"; claim.decision = None; await session.commit(); await session.refresh(claim); return _claim_payload(claim)

@router.post("/{claim_id}/reject", response_model=ClaimResponse, summary="Reject claim")
async def reject_claim(claim_id: uuid.UUID, payload: ClaimDecisionRequest, session: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    claim = await _get_claim(session, claim_id)
    claim.status = "rejected"
    claim.decision = "denied"
    claim.decision_reason = payload.reason
    claim.approved_amount = Decimal("0")
    await session.commit()
    await session.refresh(claim)
    return _claim_payload(claim)

@router.get("/{claim_id}/history", summary="Claim audit trail")
async def claim_history(claim_id: uuid.UUID, session: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    claim = await _get_claim(session, claim_id)
    events = [{"type":"claim", "status":claim.status, "decision":claim.decision, "created_at":claim.created_at.isoformat()}]
    for e in (await session.scalars(select(RuleExecution).where(RuleExecution.claim_id == claim.id))).all():
        events.append({"type":"rule_execution", "outcome":e.outcome, "message":e.message, "created_at":e.created_at.isoformat()})
    for p in (await session.scalars(select(Payment).where(Payment.claim_id == claim.id))).all():
        events.append({"type":"payment", "status":p.status, "amount":str(p.amount), "created_at":p.created_at.isoformat()})
    return {"items": sorted(events, key=lambda x: x["created_at"]), "total": len(events)}

@router.get("/{claim_id}/documents", summary="List claim documents")
async def list_documents(claim_id: uuid.UUID, session: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    await _get_claim(session, claim_id)
    docs = (await session.scalars(select(ClaimDocument).where(ClaimDocument.claim_id == claim_id))).all()
    items = [{"id": str(x.id), "document_type": x.document_type, "file_name": x.file_name, "blob_url": x.blob_url, "blob_path": x.blob_path, "content_type": x.content_type or x.mime_type, "sha256": x.sha256, "size_bytes": x.size_bytes, "signed_url": (x.blob_url or f"https://blob.local/{x.id}?sig=dev")} for x in docs]
    return {"items": items, "total": len(items)}

@router.post("/{claim_id}/documents", status_code=201, summary="Upload or register claim document")
async def upload_document(
    request: Request,
    claim_id: uuid.UUID,
    file: UploadFile | None = File(default=None),
    document_type: str = Form(default="supporting"),
    session: AsyncSession = Depends(get_db),
    blob_client: BlobClientProtocol = Depends(get_blob_client),
) -> dict[str, Any]:
    await _get_claim(session, claim_id)
    content_type = request.headers.get("content-type", "")
    payload: dict[str, Any] = {}
    data: bytes | None = None
    file_name = "document.txt"
    if file is not None:
        data = await file.read()
        file_name = file.filename or file_name
        payload = {"document_type": document_type, "file_name": file_name, "mime_type": file.content_type}
    elif "application/json" in content_type:
        payload = await request.json()
        file_name = payload.get("file_name", file_name)
    if data is not None:
        blob_name = f"claims/{claim_id}/documents/{uuid.uuid4().hex}-{file_name}"
        meta = await blob_client.upload("claims", blob_name, data, payload.get("mime_type") or "application/octet-stream")
        sha = hashlib.sha256(data).hexdigest()
        doc = ClaimDocument(claim_id=claim_id, document_type=payload.get("document_type", "supporting"), file_name=file_name, mime_type=meta.content_type, content_type=meta.content_type, size_bytes=meta.size, sha256=sha, blob_url=meta.url, blob_path=blob_name, blob_container="claims", extraction_status="registered", extracted_content=payload.get("extracted_content"))
    else:
        doc = ClaimDocument(claim_id=claim_id, document_type=payload.get("document_type", "supporting"), file_name=file_name, mime_type=payload.get("mime_type"), content_type=payload.get("content_type") or payload.get("mime_type"), size_bytes=payload.get("size_bytes"), sha256=payload.get("sha256"), blob_url=payload.get("blob_url"), blob_path=payload.get("blob_path"), blob_container=payload.get("blob_container"), extraction_status="registered", extracted_content=payload.get("extracted_content"))
    session.add(doc); await session.commit(); await session.refresh(doc)
    signed = await blob_client.generate_sas(doc.blob_container or "claims", doc.blob_path, permissions="r") if doc.blob_path else (doc.blob_url or f"https://blob.local/{doc.id}?sig=dev")
    return {"id": str(doc.id), "claim_id": str(doc.claim_id), "file_name": doc.file_name, "blob_path": doc.blob_path, "content_type": doc.content_type or doc.mime_type, "sha256": doc.sha256, "size_bytes": doc.size_bytes, "signed_url": signed}


@router.post("/{claim_id}/documents/presign", summary="Create write SAS for direct document upload")
async def presign_document_upload(request: Request, claim_id: uuid.UUID, payload: dict, session: AsyncSession = Depends(get_db), blob_client: BlobClientProtocol = Depends(get_blob_client), _identity: object = Depends(verify_agent_identity)) -> dict[str, Any]:
    await _get_claim(session, claim_id)
    file_name = payload.get("file_name", "document.bin")
    blob_name = payload.get("blob_name") or f"claims/{claim_id}/documents/{uuid.uuid4().hex}-{file_name}"
    url = await blob_client.generate_sas("claims", blob_name, ttl_minutes=int(payload.get("ttl_minutes", 15)), permissions="cw")
    return {"container": "claims", "blob_name": blob_name, "upload_url": url, "permissions": "cw", "expires_in_minutes": int(payload.get("ttl_minutes", 15))}


@router.get("/{claim_id}/documents/{document_id}/download", summary="Create read SAS for document download")
async def download_document(claim_id: uuid.UUID, document_id: uuid.UUID, redirect: bool = Query(False), session: AsyncSession = Depends(get_db), blob_client: BlobClientProtocol = Depends(get_blob_client)):
    await _get_claim(session, claim_id)
    doc = await session.get(ClaimDocument, document_id)
    if doc is None or doc.claim_id != claim_id:
        raise HTTPException(status_code=404, detail="Document not found")
    url = await blob_client.generate_sas(doc.blob_container or "claims", doc.blob_path or str(doc.id), permissions="r") if doc.blob_path else (doc.blob_url or f"https://blob.local/{doc.id}?sig=dev")
    if redirect:
        from fastapi.responses import RedirectResponse
        return RedirectResponse(url)
    return {"download_url": url, "permissions": "r", "document_id": str(doc.id)}

@router.get("/{claim_id}/rule-executions", summary="Get rule execution log")
async def get_rule_executions(claim_id: uuid.UUID, session: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    await _get_claim(session, claim_id); rows = (await session.scalars(select(RuleExecution).where(RuleExecution.claim_id == claim_id))).all(); return {"items": [{"id":str(r.id), "outcome":r.outcome, "message":r.message, "outputs":r.outputs} for r in rows], "total": len(rows)}

@router.post("/{claim_id}/payment", response_model=PaymentResponse, summary="Initiate payment for approved claim")
@agent_only(agent_types=[AgentType.COPILOT, AgentType.FOUNDRY], require_scopes=["payment:initiate"])
async def initiate_payment(request: Request, claim_id: uuid.UUID, payload: PaymentCreateRequest, session: AsyncSession = Depends(get_db)) -> Payment:
    claim = await _get_claim(session, claim_id)
    if payload.claim_id != claim_id: raise HTTPException(status_code=422, detail="Payload claim_id must match path")
    payment = Payment(tenant_id=get_current_tenant_id(), claim_id=claim.id, transaction_id=f"PAY-{uuid.uuid4().hex[:12].upper()}", claim_number=claim.claim_number, domain=claim.domain, amount=payload.amount, currency=payload.currency, method=payload.method, status="pending", initiated_at=datetime.now(timezone.utc), payload=payload.payload)
    session.add(payment); await session.commit(); await session.refresh(payment); await publish_event("PaymentInitiated", {"payment_id": str(payment.id), "claim_id": str(claim.id), "amount": str(payment.amount)}); return payment
