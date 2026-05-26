"""ICD-10 validation.

ICD-10-CM (HHS / CDC NCHS) — diagnosis codes used in US claims and
adopted broadly. Format: letter, 2 digits, optional dot + 1-4 alphanumerics.
ICD-10-PCS (CMS) — inpatient procedure codes, 7 character alphanumeric,
excluding letters I and O.
"""
from __future__ import annotations

import re

_ICD10_CM_RE = re.compile(r"^[A-TV-Z][0-9][0-9A-Z](\.[0-9A-Z]{1,4})?$")
_ICD10_PCS_RE = re.compile(r"^[0-9A-HJ-NP-Z]{7}$")


def is_valid_icd10_cm(code: str) -> bool:
    """Return True if `code` matches the ICD-10-CM diagnosis-code pattern."""
    if not isinstance(code, str):
        return False
    return bool(_ICD10_CM_RE.match(code.strip().upper()))


def is_valid_icd10_pcs(code: str) -> bool:
    """Return True if `code` is a 7-char ICD-10-PCS procedure code."""
    if not isinstance(code, str):
        return False
    return bool(_ICD10_PCS_RE.match(code.strip().upper()))
