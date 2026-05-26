"""MS-DRG validation.

CMS Medicare Severity Diagnosis Related Groups (MS-DRG) are numbered
001-999. Some numbers are retired but still within range.
"""
from __future__ import annotations


def is_valid_drg(code: str | int) -> bool:
    """Return True if `code` is a 3-digit MS-DRG (001-999)."""
    try:
        if isinstance(code, str):
            if not code.isdigit() or len(code) != 3:
                return False
            n = int(code)
        else:
            n = int(code)
    except (TypeError, ValueError):
        return False
    return 1 <= n <= 999
