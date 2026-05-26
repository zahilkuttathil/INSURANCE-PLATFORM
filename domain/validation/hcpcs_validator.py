"""HCPCS Level II validator.

Source: CMS HCPCS Level II uses one alphabetic prefix followed by four digits;
CPT Category I uses five digits and is intentionally distinguished here.
"""
from __future__ import annotations

import re

_HCPCS_LEVEL_II = re.compile(r"^[A-V]\d{4}$")
_CPT_CATEGORY_I = re.compile(r"^\d{5}$")


def is_valid_hcpcs_level_ii(code: str) -> bool:
    """Return True only for HCPCS Level II (A-V + 4 digits), not CPT."""
    return isinstance(code, str) and bool(_HCPCS_LEVEL_II.fullmatch(code.strip().upper()))


def is_cpt_category_i(code: str) -> bool:
    """Return True for CPT Category I five-digit numeric codes."""
    return isinstance(code, str) and bool(_CPT_CATEGORY_I.fullmatch(code.strip()))
