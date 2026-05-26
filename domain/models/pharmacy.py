"""Pharmacy claim (NCPDP Telecommunication / Universal Claim Form).

Reference: NCPDP Telecommunication Standard D.0; FDA NDC Directory
(11-digit NDC); CMS formulary tier conventions.
"""
from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import Field, field_validator

from .common import ClaimBase, ClaimType, LineItemBase, Money


class FormularyTier(int, Enum):
    TIER_1_GENERIC = 1
    TIER_2_PREFERRED_BRAND = 2
    TIER_3_NON_PREFERRED_BRAND = 3
    TIER_4_SPECIALTY = 4
    TIER_5_SELECT_CARE = 5


class PharmacyLine(LineItemBase):
    ndc_code: str = Field(..., description="11-digit NDC (5-4-2)")
    drug_name: str
    days_supply: int = Field(..., ge=1, le=365)
    quantity_dispensed: float = Field(..., gt=0)
    formulary_tier: FormularyTier = FormularyTier.TIER_1_GENERIC
    prior_auth_required: bool = False
    prior_auth_number: Optional[str] = None

    @field_validator("ndc_code")
    @classmethod
    def _ndc_basic(cls, v: str) -> str:
        digits = v.replace("-", "")
        if not (digits.isdigit() and len(digits) == 11):
            raise ValueError("NDC must be 11 digits (5-4-2 hyphenated or contiguous)")
        return v


class PharmacyClaim(ClaimBase):
    claim_type: ClaimType = ClaimType.PHARMACY
    pharmacy_ncpdp_id: str = Field(..., description="NCPDP-assigned 7-digit pharmacy ID")
    prescriber_npi: str
    rx_number: str
    service_line: PharmacyLine
    patient_pay_amount: Optional[Money] = None
