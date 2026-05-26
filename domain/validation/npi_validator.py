"""NPI (National Provider Identifier) validation.

CMS NPI is a 10-digit number; the 10th digit is a check digit computed
via Luhn over the 9-digit identifier prefixed with the issuer prefix
'80840' (per CMS NPI Final Rule, ISO/IEC 7812 / 45 CFR 162.406).
"""
from __future__ import annotations

_PREFIX = "80840"


def _luhn_check(digits: str) -> bool:
    total = 0
    # process right-to-left; double every second digit
    for i, ch in enumerate(reversed(digits)):
        d = int(ch)
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0


def is_valid_npi(code: str) -> bool:
    """Return True if `code` is a 10-digit NPI with valid Luhn checksum."""
    if not isinstance(code, str):
        return False
    s = code.strip()
    if not (s.isdigit() and len(s) == 10):
        return False
    return _luhn_check(_PREFIX + s)
