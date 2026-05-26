"""Medical Institutional claim (UB-04 / CMS-1450).

Reference: National Uniform Billing Committee (NUBC) UB-04 manual;
MS-DRG (CMS), ICD-10-PCS (CMS), revenue codes (NUBC).
"""
from __future__ import annotations

from typing import List, Optional

from pydantic import Field, field_validator

from .common import ClaimBase, ClaimType, LineItemBase, Provider


class UB04Line(LineItemBase):
    """A single revenue-code line on a UB-04 (FL 42-49)."""

    revenue_code: str = Field(..., min_length=4, max_length=4, description="4-digit NUBC revenue code")
    hcpcs_code: Optional[str] = None


class MedicalInstitutionalClaim(ClaimBase):
    """Inpatient / institutional facility claim on UB-04."""

    claim_type: ClaimType = ClaimType.MEDICAL_INSTITUTIONAL
    billing_facility: Provider
    type_of_bill: str = Field(..., min_length=3, max_length=4, description="UB-04 FL 4 Type of Bill")
    admission_date: Optional[str] = None
    discharge_date: Optional[str] = None
    drg_code: Optional[str] = Field(default=None, description="MS-DRG 001-999 (CMS)")
    icd10_pcs_codes: List[str] = Field(
        default_factory=list,
        description="ICD-10-PCS procedure codes (7-char alphanumeric)",
    )
    diagnosis_codes: List[str] = Field(..., min_length=1, description="ICD-10-CM diagnosis codes")
    service_lines: List[UB04Line] = Field(..., min_length=1)

    @field_validator("type_of_bill")
    @classmethod
    def _tob_digits(cls, v: str) -> str:
        if not v.isdigit():
            raise ValueError("type_of_bill must be numeric")
        return v
