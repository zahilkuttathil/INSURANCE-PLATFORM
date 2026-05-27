"""Claim schemas."""
from __future__ import annotations
import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field
from api.security.input_validation import SanitizedModel

class ClaimBase(SanitizedModel):
    model_config = ConfigDict(from_attributes=True, extra="forbid")
    claim_number: str = Field(..., min_length=1, max_length=64)
    domain: str = Field(default="medical_professional", max_length=64)
    transaction_id: Optional[str] = Field(default=None, max_length=64)
    policy_id: Optional[uuid.UUID] = None
    customer_id: Optional[uuid.UUID] = None
    claimed_amount: Optional[Decimal] = None
    service_date: Optional[date] = None
    received_date: Optional[date] = None
    provider_name: Optional[str] = None
    provider_npi: Optional[str] = None

class ClaimCreateRequest(ClaimBase):
    line_items: list[dict] = Field(default_factory=list)
    documents: list[dict] = Field(default_factory=list)
    description: Optional[str] = None
    external_ref: Optional[str] = None

class ClaimUpdateRequest(SanitizedModel):
    model_config = ConfigDict(extra="forbid")
    status: Optional[str] = None
    decision: Optional[str] = None
    decision_reason: Optional[str] = None
    approved_amount: Optional[Decimal] = None
    paid_amount: Optional[Decimal] = None
    notes: Optional[str] = None
    assignee: Optional[str] = None

class ClaimDecisionRequest(SanitizedModel):
    model_config = ConfigDict(extra="forbid")
    reason: str = Field(..., min_length=1, max_length=512)
    approved_amount: Optional[Decimal] = None
    notes: Optional[str] = None
    reason_codes: list[str] = Field(default_factory=list)

class ClaimResponse(ClaimBase):
    id: uuid.UUID
    status: str
    decision: Optional[str] = None
    decision_reason: Optional[str] = None
    confidence_score: Optional[Decimal] = None
    approved_amount: Optional[Decimal] = None
    paid_amount: Optional[Decimal] = None
    created_at: datetime
    updated_at: datetime
    line_items: list[dict] = Field(default_factory=list)
    documents: list[dict] = Field(default_factory=list)
    decision_history: list[dict] = Field(default_factory=list)

class ClaimListResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    items: list[ClaimResponse]
    total: int
    offset: int = 0
    limit: int = 50
