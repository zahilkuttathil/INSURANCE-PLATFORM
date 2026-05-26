"""CDT (Code on Dental Procedures and Nomenclature) validation.

Maintained by the ADA. Format: 'D' followed by 4 digits (D0000-D9999).
"""
from __future__ import annotations

import re

_CDT_RE = re.compile(r"^D\d{4}$")


def is_valid_cdt(code: str) -> bool:
    """Return True if `code` matches the ADA CDT pattern Dnnnn."""
    if not isinstance(code, str):
        return False
    return bool(_CDT_RE.match(code.strip().upper()))
