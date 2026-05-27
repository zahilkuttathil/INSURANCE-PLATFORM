"""Medical code validators and central validation dispatcher."""
from __future__ import annotations

from typing import Optional

from pydantic import BaseModel

from .icd10_validator import is_valid_icd10_cm, is_valid_icd10_pcs
from .cpt_validator import is_valid_cpt_hcpcs
from .cdt_validator import is_valid_cdt
from .ndc_validator import is_valid_ndc, normalize_ndc
from .drg_validator import is_valid_drg
from .revenue_code_validator import is_valid_revenue_code
from .npi_validator import is_valid_npi
from .hcpcs_validator import is_cpt_category_i, is_valid_hcpcs_level_ii
from .ada_tooth_validator import is_valid_ada_tooth_number
from .bin_pcn_validator import is_valid_bin, is_valid_bin_pcn, is_valid_pcn
from .place_of_service_validator import VALID_POS_CODES, is_valid_place_of_service


class ValidationResult(BaseModel):
    """Structured result returned by validate_code."""

    system: str
    code: str
    valid: bool
    normalized_code: Optional[str] = None
    message: str = ""


def validate_code(system: str, code: str) -> ValidationResult:
    """Dispatch validation by code system name."""
    key = system.strip().lower().replace("-", "_")
    raw = str(code).strip()
    normalized = raw.upper()
    validators = {
        "icd10_cm": is_valid_icd10_cm,
        "icd10cm": is_valid_icd10_cm,
        "icd10_pcs": is_valid_icd10_pcs,
        "icd10pcs": is_valid_icd10_pcs,
        "cpt": lambda c: is_cpt_category_i(c) and is_valid_cpt_hcpcs(c),
        "cpt_hcpcs": is_valid_cpt_hcpcs,
        "hcpcs": is_valid_hcpcs_level_ii,
        "hcpcs_level_ii": is_valid_hcpcs_level_ii,
        "cdt": is_valid_cdt,
        "ndc": is_valid_ndc,
        "drg": is_valid_drg,
        "revenue": is_valid_revenue_code,
        "revenue_code": is_valid_revenue_code,
        "npi": is_valid_npi,
        "ada_tooth": is_valid_ada_tooth_number,
        "tooth": is_valid_ada_tooth_number,
        "bin": is_valid_bin,
        "pcn": is_valid_pcn,
        "pos": is_valid_place_of_service,
        "place_of_service": is_valid_place_of_service,
    }
    if key not in validators:
        return ValidationResult(system=system, code=raw, valid=False, message=f"unknown code system: {system}")
    valid = validators[key](raw)
    if key == "ndc" and valid:
        normalized = normalize_ndc(raw) or normalized
    elif key in {"pos", "place_of_service"}:
        normalized = raw.zfill(2)
    return ValidationResult(
        system=system,
        code=raw,
        valid=valid,
        normalized_code=normalized if valid else None,
        message="valid" if valid else f"invalid {system} code",
    )


__all__ = [
    "ValidationResult", "validate_code",
    "is_valid_icd10_cm", "is_valid_icd10_pcs", "is_valid_cpt_hcpcs",
    "is_valid_cdt", "is_valid_ndc", "normalize_ndc", "is_valid_drg",
    "is_valid_revenue_code", "is_valid_npi", "is_valid_hcpcs_level_ii",
    "is_cpt_category_i", "is_valid_ada_tooth_number", "is_valid_bin",
    "is_valid_pcn", "is_valid_bin_pcn", "VALID_POS_CODES", "is_valid_place_of_service",
]
