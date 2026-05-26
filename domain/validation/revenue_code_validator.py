"""NUBC Revenue Code validation.

National Uniform Billing Committee (NUBC) revenue codes appear on UB-04
form locator 42. They are 4-digit numeric (leading zero may be present;
HIPAA mandates 4-digit form, e.g. '0450' for Emergency Room - General).
"""
from __future__ import annotations


def is_valid_revenue_code(code: str) -> bool:
    """Return True if `code` is a 4-digit NUBC revenue code."""
    if not isinstance(code, str):
        return False
    s = code.strip()
    return s.isdigit() and len(s) == 4
