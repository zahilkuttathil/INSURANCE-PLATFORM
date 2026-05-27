"""Policy schemas."""

from __future__ import annotations

import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field
from api.security.input_validation import SanitizedModel


class PolicyBase(SanitizedModel):
    model_config = ConfigDict(from_attributes=True, extra="forbid")

    policy_number: str = Field(..., min_length=1, max_length=64)
    customer_id: Optional[uuid.UUID] = None
    domain: str = Field(default="health", max_length=64)
    plan_type: Optional[str] = None
    group_number: Optional[str] = None
    status: str = Field(default="active", max_length=32)
    effective_date: Optional[date] = None
    expiration_date: Optional[date] = None
    coverage_limit: Optional[Decimal] = None
    deductible: Optional[Decimal] = None
    copay: Optional[Decimal] = None
    coinsurance: Optional[Decimal] = None
    out_of_pocket_max: Optional[Decimal] = None
    premium: Optional[Decimal] = None


class PolicyCreateRequest(PolicyBase):
    pass


class PolicyUpdateRequest(SanitizedModel):
    model_config = ConfigDict(extra="forbid")
    status: Optional[str] = None
    plan_type: Optional[str] = None
    coverage_limit: Optional[Decimal] = None
    deductible: Optional[Decimal] = None
    copay: Optional[Decimal] = None
    coinsurance: Optional[Decimal] = None
    out_of_pocket_max: Optional[Decimal] = None
    premium: Optional[Decimal] = None
    expiration_date: Optional[date] = None


class PolicyResponse(PolicyBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime
