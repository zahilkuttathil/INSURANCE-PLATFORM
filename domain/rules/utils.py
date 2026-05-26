"""Internal helpers for claim-rule implementations."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any


def get_value(obj: Any, name: str, default: Any = None) -> Any:
    if isinstance(obj, dict):
        return obj.get(name, default)
    return getattr(obj, name, default)


def amount(value: Any) -> Decimal:
    if isinstance(value, dict):
        value = value.get("amount", 0)
    elif hasattr(value, "amount"):
        value = value.amount
    return Decimal(str(value or 0))


def lines(claim: Any) -> list[Any]:
    return list(get_value(claim, "service_lines", []) or get_value(claim, "lines", []) or [])


def code(line: Any) -> str | None:
    return get_value(line, "cpt_hcpcs_code") or get_value(line, "cpt_code") or get_value(line, "procedure_code") or get_value(line, "code")


def service_year(line: Any) -> int | None:
    d = get_value(line, "service_date")
    if isinstance(d, date):
        return d.year
    if isinstance(d, str) and len(d) >= 4:
        return int(d[:4])
    return None
