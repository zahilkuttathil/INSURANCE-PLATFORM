"""NDC (National Drug Code) validation.

FDA NDC Directory uses three segments: labeler-product-package. Common
hyphenated formats are 4-4-2, 5-3-2, and 5-4-1; CMS / billing use the
HIPAA-standard 11-digit (5-4-2) form.
"""
from __future__ import annotations

import re

_HYPHENATED = re.compile(r"^(\d{4,5})-(\d{3,4})-(\d{1,2})$")


def normalize_ndc(code: str) -> str | None:
    """Convert a hyphenated NDC into the 11-digit billing form.

    Returns the 11-digit string, or None when the input is unparseable.
    Pads each segment to 5-4-2 by prepending zeros where needed (CMS rule).
    """
    if not isinstance(code, str):
        return None
    s = code.strip()
    if s.isdigit() and len(s) == 11:
        return s
    m = _HYPHENATED.match(s)
    if not m:
        return None
    labeler, product, package = m.groups()
    return f"{labeler.zfill(5)}{product.zfill(4)}{package.zfill(2)}"


def is_valid_ndc(code: str) -> bool:
    """Return True if `code` is either an 11-digit NDC or convertible to one."""
    return normalize_ndc(code) is not None
