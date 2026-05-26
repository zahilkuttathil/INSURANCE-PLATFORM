"""Medical Professional claim (CMS-1500 / HCFA-1500).

Reference: CMS-1500 (08-05) form instructions; ICD-10-CM (HHS),
CPT (AMA), HCPCS Level II (CMS), Place of Service codes (CMS).
"""
from __future__ import annotations

from typing import List, Optional

from pydantic import Field, field_validator

from .common import ClaimBase, ClaimType, LineItemBase, Provider


# CMS Place of Service codes - common subset
VALID_POS_CODES = {
    "01", "02", "03", "04", "05", "06", "07", "08", "09", "10",
    "11", "12", "13", "14", "15", "16", "17", "18", "19", "20",
    "21", "22", "23", "24", "25", "26", "31", "32", "33", "34",
    "41", "42", "49", "50", "51", "52", "53", "54", "55", "56",
    "57", "58", "60", "61", "62", "65", "71", "72", "81", "99",
}


class CMS1500Line(LineItemBase):
    """A single 24A-24J service line on a CMS-1500."""

    cpt_hcpcs_code: str = Field(..., description="CPT (cat I/II/III) or HCPCS Level II code")
    modifiers: List[str] = Field(default_factory=list, max_length=4)
    place_of_service: str = Field(..., min_length=2, max_length=2)
    diagnosis_pointers: List[int] = Field(
        default_factory=list,
        description="1-indexed pointers into the claim diagnosis_codes list (max 4 per CMS-1500)",
        max_length=4,
    )
    rendering_provider_npi: Optional[str] = None

    @field_validator("place_of_service")
    @classmethod
    def _pos_valid(cls, v: str) -> str:
        if v not in VALID_POS_CODES:
            raise ValueError(f"invalid CMS Place of Service code: {v}")
        return v


class MedicalProfessionalClaim(ClaimBase):
    """Outpatient / professional medical claim on CMS-1500."""

    claim_type: ClaimType = ClaimType.MEDICAL_PROFESSIONAL
    billing_provider: Provider
    rendering_provider: Optional[Provider] = None
    referring_provider: Optional[Provider] = None
    diagnosis_codes: List[str] = Field(
        ..., min_length=1, max_length=12,
        description="ICD-10-CM diagnosis codes, in priority order (Box 21)"
    )
    service_lines: List[CMS1500Line] = Field(..., min_length=1)
    prior_authorization_number: Optional[str] = None
