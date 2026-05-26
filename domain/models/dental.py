"""Dental claim (ADA Dental Claim Form, 2019/2024 versions).

Reference: American Dental Association (ADA) Dental Claim Form;
CDT (Code on Dental Procedures and Nomenclature) maintained by ADA.
"""
from __future__ import annotations

from typing import List, Optional, Set

from pydantic import Field, field_validator

from .common import ClaimBase, ClaimType, LineItemBase, Provider


# Permanent dentition (1-32) + primary letters + supernumeraries (51-82).
_VALID_TOOTH_NUMBERS: Set[str] = (
    {str(i) for i in range(1, 33)}
    | {chr(c) for c in range(ord("A"), ord("T") + 1)}
    | {str(i) for i in range(51, 83)}
)
_VALID_SURFACES = set("MODBLIF")  # Mesial, Occlusal, Distal, Buccal, Lingual, Incisal, Facial


class DentalLine(LineItemBase):
    """ADA claim line - one CDT procedure."""

    cdt_code: str = Field(..., description="ADA CDT procedure code, format Dnnnn")
    tooth_number: Optional[str] = Field(
        default=None,
        description="Permanent (1-32), primary (A-T), or supernumerary (51-82)",
    )
    tooth_surfaces: List[str] = Field(default_factory=list, max_length=5)

    @field_validator("tooth_number")
    @classmethod
    def _tooth(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        if v not in _VALID_TOOTH_NUMBERS:
            raise ValueError(f"invalid tooth number: {v}")
        return v

    @field_validator("tooth_surfaces")
    @classmethod
    def _surfaces(cls, v: List[str]) -> List[str]:
        for s in v:
            if s not in _VALID_SURFACES:
                raise ValueError(f"invalid tooth surface code: {s}")
        return v


class DentalClaim(ClaimBase):
    """ADA Dental Claim Form."""

    claim_type: ClaimType = ClaimType.DENTAL
    billing_dentist: Provider
    treating_dentist: Optional[Provider] = None
    place_of_treatment: str = Field(default="11", description="ADA place of treatment code")
    service_lines: List[DentalLine] = Field(..., min_length=1)
    predetermination: bool = False
