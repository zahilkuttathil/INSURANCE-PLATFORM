"""Payment schemas."""

from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field
from api.security.input_validation import SanitizedModel


class PaymentCreateRequest(SanitizedModel):
    model_config = ConfigDict(extra="forbid")

    claim_id: uuid.UUID
    amount: Decimal = Field(..., gt=0)
    currency: str = Field(default="USD", min_length=3, max_length=3)
    method: Optional[str] = Field(default="ach", max_length=32)
    payload: Optional[dict] = None


class PaymentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True, extra="forbid")

    id: uuid.UUID
    claim_id: uuid.UUID
    transaction_id: str
    claim_number: str
    domain: str
    amount: Decimal
    currency: str
    method: Optional[str] = None
    status: str
    initiated_at: Optional[datetime] = None
    confirmed_at: Optional[datetime] = None
    reversed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
