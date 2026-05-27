"""Underwriting schemas."""

from __future__ import annotations

import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field
from api.security.input_validation import SanitizedModel


class UnderwritingAnalyzeRequest(SanitizedModel):
    model_config = ConfigDict(extra="forbid")
    application_id: uuid.UUID
    document_ids: list[uuid.UUID] = Field(default_factory=list)
    notes: Optional[str] = None


class UnderwritingDecisionRequest(SanitizedModel):
    model_config = ConfigDict(extra="forbid")
    application_id: Optional[uuid.UUID] = None
    decision: str = Field(..., pattern="^(approve|decline|refer|postpone)$")
    risk_class: Optional[str] = None
    risk_score: Optional[Decimal] = None
    reason: Optional[str] = None


class UnderwritingApplicationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True, extra="forbid")

    id: uuid.UUID
    application_number: str
    customer_id: Optional[uuid.UUID] = None
    product_type: str
    status: str
    decision: Optional[str] = None
    decision_reason: Optional[str] = None
    requested_coverage: Optional[Decimal] = None
    annual_premium: Optional[Decimal] = None
    risk_class: Optional[str] = None
    risk_score: Optional[Decimal] = None
    application_date: Optional[date] = None
    decision_date: Optional[date] = None
    created_at: datetime
    updated_at: datetime
