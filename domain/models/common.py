"""Shared building blocks for all claim and underwriting models.

These types are intentionally framework-agnostic and use Pydantic v2 syntax.
"""
from __future__ import annotations

from datetime import date, datetime, timezone
from decimal import Decimal
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------

class Currency(str, Enum):
    CAD = "CAD"
    USD = "USD"
    EUR = "EUR"
    GBP = "GBP"


class ClaimStatus(str, Enum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    IN_REVIEW = "in_review"
    NEEDS_INFO = "needs_info"
    APPROVED = "approved"
    DENIED = "denied"
    PAID = "paid"


class ClaimType(str, Enum):
    MEDICAL_PROFESSIONAL = "medical_professional"
    MEDICAL_INSTITUTIONAL = "medical_institutional"
    DENTAL = "dental"
    PHARMACY = "pharmacy"
    VISION_MEDICAL = "vision_medical"
    VISION_BENEFIT = "vision_benefit"
    REIMBURSEMENT = "reimbursement"
    LIFE = "life"


class Sex(str, Enum):
    M = "M"
    F = "F"
    X = "X"


# ---------------------------------------------------------------------------
# Value types
# ---------------------------------------------------------------------------

class Money(BaseModel):
    """An amount in a particular currency.

    Uses Decimal to avoid floating-point drift for monetary math.
    """

    model_config = ConfigDict(frozen=True)

    amount: Decimal = Field(..., ge=Decimal("0"))
    currency: Currency = Currency.CAD

    @field_validator("amount", mode="before")
    @classmethod
    def _coerce(cls, v):
        if isinstance(v, float):
            return Decimal(str(v))
        return v


class Address(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    line1: str
    line2: Optional[str] = None
    city: str
    region: str = Field(..., description="Province or state code, e.g. ON, CA")
    postal_code: str
    country: str = "CA"


class Person(BaseModel):
    """A minimally identified person on a claim."""

    model_config = ConfigDict(str_strip_whitespace=True)

    first_name: str
    last_name: str
    date_of_birth: date
    sex: Sex = Sex.X
    address: Optional[Address] = None
    member_id: Optional[str] = Field(default=None, description="Plan member identifier")


class Provider(BaseModel):
    """A licensed healthcare provider (clinician or facility)."""

    model_config = ConfigDict(str_strip_whitespace=True)

    npi: str = Field(..., description="10-digit US National Provider Identifier")
    name: str
    taxonomy: Optional[str] = Field(default=None, description="Provider taxonomy / specialty code")
    in_network: bool = True
    address: Optional[Address] = None


class LineItemBase(BaseModel):
    """Abstract base for individual claim service lines."""

    model_config = ConfigDict(str_strip_whitespace=True)

    line_number: int = Field(..., ge=1)
    service_date: date
    units: Decimal = Field(default=Decimal("1"), gt=0)
    billed_amount: Money


# ---------------------------------------------------------------------------
# Claim base
# ---------------------------------------------------------------------------

class ClaimBase(BaseModel):
    """Base envelope shared by every claim type."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    claim_id: str = Field(..., min_length=1)
    claim_type: ClaimType
    status: ClaimStatus = ClaimStatus.SUBMITTED
    policy_number: str
    member: Person
    submitted_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    total_billed: Money

    @field_validator("claim_id")
    @classmethod
    def _claim_id_format(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("claim_id must not be blank")
        return v
