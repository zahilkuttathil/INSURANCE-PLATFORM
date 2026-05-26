"""Reimbursement claim (member-submitted receipts).

Supports multi-currency receipts; expects FX rate captured at incurred
date for conversion into the plan currency.
"""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import List, Optional

from pydantic import Field, field_validator

from .common import ClaimBase, ClaimType, Currency, LineItemBase, Money


class Receipt(LineItemBase):
    vendor_name: str
    description: str
    incurred_date: date
    receipt_currency: Currency = Currency.CAD
    fx_rate_to_plan: Decimal = Field(default=Decimal("1"), gt=0, description="FX rate captured at incurred_date")
    receipt_image_uri: Optional[str] = None

    @field_validator("fx_rate_to_plan", mode="before")
    @classmethod
    def _coerce(cls, v):
        if isinstance(v, float):
            return Decimal(str(v))
        return v


class ReimbursementClaim(ClaimBase):
    claim_type: ClaimType = ClaimType.REIMBURSEMENT
    plan_currency: Currency = Currency.CAD
    receipts: List[Receipt] = Field(..., min_length=1)
