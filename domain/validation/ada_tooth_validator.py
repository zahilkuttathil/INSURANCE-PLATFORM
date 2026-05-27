"""ADA Universal/National Tooth Designation validator.

Source: ADA claim form instructions use permanent teeth 1-32 and
supernumerary permanent teeth 51-82 in the Universal Numbering System.
"""
from __future__ import annotations


def is_valid_ada_tooth_number(tooth: str | int) -> bool:
    """Return True for permanent (1-32) or supernumerary (51-82) tooth numbers."""
    try:
        n = int(str(tooth).strip())
    except (TypeError, ValueError):
        return False
    return 1 <= n <= 32 or 51 <= n <= 82
