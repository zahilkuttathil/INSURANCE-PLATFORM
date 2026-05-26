"""Claim schemas."""

from __future__ import annotations

import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ClaimBase(BaseModel):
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
    pass


class ClaimUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: Optional[str] = None
    decision: Optional[str] = None
    decision_reason: Optional[str] = None
    approved_amount: Optional[Decimal] = None
    paid_amount: Optional[Decimal] = None


class ClaimDecisionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    reason: str = Field(..., min_length=1, max_length=512)
    approved_amount: Optional[Decimal] = None
    notes: Optional[str] = None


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
