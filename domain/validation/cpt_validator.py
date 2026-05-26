"""CPT / HCPCS Level II validation.

CPT is maintained by the AMA. Category I: 5 numeric digits.
Category II: 4 digits + 'F'. Category III: 4 digits + 'T'.
HCPCS Level II: 1 letter + 4 digits.
"""
from __future__ import annotations

import re

_CAT_I = re.compile(r"^\d{5}$")
_CAT_II = re.compile(r"^\d{4}F$")
_CAT_III = re.compile(r"^\d{4}T$")
_HCPCS_II = re.compile(r"^[A-CE-HJ-MP-V]\d{4}$")


def is_valid_cpt_hcpcs(code: str) -> bool:
    """Return True for any valid CPT (I/II/III) or HCPCS Level II code."""
    if not isinstance(code, str):
        return False
    c = code.strip().upper()
    if _CAT_I.match(c):
        # Category I: rough sanity — must be in 00100..99607 range
        n = int(c)
        return 100 <= n <= 99607
    return bool(_CAT_II.match(c) or _CAT_III.match(c) or _HCPCS_II.match(c))
