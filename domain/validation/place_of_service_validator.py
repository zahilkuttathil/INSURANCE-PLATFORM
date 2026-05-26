"""CMS Place of Service (POS) validator.

Source: CMS POS code set uses two-digit facility/location codes; reserved or
unassigned values are not valid for claim submission.
"""
from __future__ import annotations

VALID_POS_CODES = {
    "01", "02", "03", "04", "05", "06", "07", "08", "09", "10",
    "11", "12", "13", "14", "15", "16", "17", "18", "19", "20",
    "21", "22", "23", "24", "25", "26", "27", "31", "32", "33",
    "34", "41", "42", "49", "50", "51", "52", "53", "54", "55",
    "56", "57", "58", "60", "61", "62", "65", "71", "72", "81", "99",
}


def is_valid_place_of_service(code: str) -> bool:
    """Return True for an active CMS POS code in 01-99."""
    return isinstance(code, str) and code.strip().zfill(2) in VALID_POS_CODES
