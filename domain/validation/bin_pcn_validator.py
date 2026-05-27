"""Pharmacy BIN/PCN validator.

Source: NCPDP Telecom D.0 identifies processors with six-digit BIN/IIN values;
PCN is a payer-defined alphanumeric processor control number.
"""
from __future__ import annotations

import re

_BIN = re.compile(r"^\d{6}$")
_PCN = re.compile(r"^[A-Z0-9][A-Z0-9_-]{0,19}$")


def is_valid_bin(bin_number: str) -> bool:
    """Return True for a six-digit pharmacy BIN/IIN."""
    return isinstance(bin_number, str) and bool(_BIN.fullmatch(bin_number.strip()))


def is_valid_pcn(pcn: str) -> bool:
    """Return True for a non-empty payer-defined PCN token."""
    return isinstance(pcn, str) and bool(_PCN.fullmatch(pcn.strip().upper()))


def is_valid_bin_pcn(bin_number: str, pcn: str) -> bool:
    """Return True when both BIN and PCN are syntactically valid."""
    return is_valid_bin(bin_number) and is_valid_pcn(pcn)
