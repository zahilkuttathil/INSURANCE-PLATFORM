"""Eight-step claims intake and adjudication pipeline."""
from __future__ import annotations

import hashlib
import uuid
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api.models.claim import Claim
from api.models.claim_document import ClaimDocument
from api.models.document_needs_attention import DocumentNeedsAttention
from api.models.payment import Payment
from api.orchestrator.locks import get_lock_strategy
from api.services.rules_runner import run_rules_for_claim

DOMAIN_KEYWORDS = {
    "medical_professional": ["cpt", "provider", "office visit", "diagnosis", "99213"],
    "medical_institutional": ["facility", "revenue", "inpatient", "drg"],
    "pharmacy": ["ndc", "drug", "rx", "prescription"],
    "dental": ["dental", "tooth", "cdt"],
    "vision_benefit": ["vision", "glasses", "lens", "frame"],
    "vision_medical": ["ophthalmology", "retina", "cataract"],
    "life": ["death", "beneficiary", "life"],
    "reimbursement": ["reimbursement", "receipt", "expense"],
    "mortgage": ["mortgage", "loan", "property", "gds", "tds"],
}

@dataclass
class OrchestratorResult:
    claim_id: uuid.UUID
    status: str
    decision: str | None
    confidence: float
    duplicate: bool = False
    routed_to_attention: bool = False
    payment_id: uuid.UUID | None = None

class ClaimOrchestrator:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def process(self, claim_input: dict[str, Any]) -> OrchestratorResult:
        external_ref = str(claim_input.get("external_ref") or claim_input.get("claim_number") or uuid.uuid4())
        ext_hash = hashlib.sha256(external_ref.encode()).hexdigest()
        existing = await self.session.scalar(select(Claim).where(Claim.transaction_id == ext_hash).limit(1))
        if existing:
            return OrchestratorResult(existing.id, existing.status, existing.decision, float(existing.confidence_score or 0), duplicate=True)
        lock = get_lock_strategy(self.session)
        if not await lock.acquire(ext_hash):
            raise ValueError("claim is already being processed")
        try:
            text = str(claim_input.get("extracted_text") or claim_input.get("description") or "")
            domain, confidence = self._classify(text, str(claim_input.get("domain") or ""))
            amount = Decimal(str(claim_input.get("claimed_amount") or claim_input.get("amount") or "100.00"))
            claim = Claim(
                claim_number=str(claim_input.get("claim_number") or f"CLM-{uuid.uuid4().hex[:10].upper()}"),
                transaction_id=ext_hash, domain=domain, policy_id=claim_input.get("policy_id"), customer_id=claim_input.get("customer_id"),
                status="received", confidence_score=Decimal(str(confidence)), claimed_amount=amount,
                service_date=claim_input.get("service_date") or date.today(), received_date=date.today(),
                provider_name=claim_input.get("provider_name", "Pipeline Provider"), provider_npi=claim_input.get("provider_npi"),
                raw_extract_snapshot={"text": text}, metadata_={"submission_type": self._submission_type(str(claim_input.get("file_name", "input.txt"))), "external_ref": external_ref},
            )
            self.session.add(claim)
            await self.session.flush()
            doc = ClaimDocument(claim_id=claim.id, document_type="intake", file_name=str(claim_input.get("file_name", "input.txt")), mime_type="text/plain", extraction_status="complete", extracted_content={"text": text}, extracted_fields={})
            self.session.add(doc)
            await self.session.flush()
            routed = False
            if confidence < 0.50:
                routed = True
                claim.status = "needs_attention"
                self.session.add(DocumentNeedsAttention(claim_id=claim.id, document_id=doc.id, reason_code="LOW_CONFIDENCE", reason_detail="Classifier confidence below 0.50", severity="medium", context={"confidence": confidence}))
                await self.session.commit()
            else:
                await self.session.commit()
                await run_rules_for_claim(self.session, claim)
            payment_id = None
            if claim.decision == "approved" and (claim.approved_amount or 0) > 0:
                payment = Payment(claim_id=claim.id, transaction_id=f"PAY-{uuid.uuid4().hex[:12].upper()}", claim_number=claim.claim_number, domain=claim.domain, amount=claim.approved_amount, currency="USD", method="ach", status="pending", payload={"source": "orchestrator"})
                self.session.add(payment)
                claim.paid_amount = Decimal("0")
                await self.session.commit()
                payment_id = payment.id
            return OrchestratorResult(claim.id, claim.status, claim.decision, confidence, False, routed, payment_id)
        finally:
            await lock.release(ext_hash)

    def _submission_type(self, file_name: str) -> str:
        lower = file_name.lower()
        if lower.endswith(".pdf"):
            return "pdf"
        if lower.endswith((".jpg", ".jpeg", ".png", ".tif", ".tiff")):
            return "image"
        return "text"

    def _classify(self, text: str, preferred: str = "") -> tuple[str, float]:
        if preferred in DOMAIN_KEYWORDS:
            return preferred, 0.90
        lower = text.lower()
        scores = {domain: sum(1 for kw in kws if kw in lower) for domain, kws in DOMAIN_KEYWORDS.items()}
        domain, score = max(scores.items(), key=lambda item: item[1])
        if score <= 0:
            return "medical_professional", 0.30
        return domain, min(0.95, 0.45 + score * 0.20)
