"""Replay historical claims through current and proposed rules."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Iterable


@dataclass(frozen=True)
class DiffReport:
    claim_id: str
    current_outcome: str
    proposed_outcome: str
    changed: bool
    current_amount: float
    proposed_amount: float
    financial_delta: float


class SimulationReplay:
    def replay(self, claims: Iterable[dict[str, Any]], current: Callable[[dict[str, Any]], dict[str, Any]], proposed: Callable[[dict[str, Any]], dict[str, Any]]) -> tuple[DiffReport, ...]:
        reports = []
        for claim in claims:
            cur = current(claim)
            prop = proposed(claim)
            cur_amount = float(cur.get("approved_amount", 0) or 0)
            prop_amount = float(prop.get("approved_amount", 0) or 0)
            reports.append(DiffReport(str(claim.get("claim_id", claim.get("application_id", "UNKNOWN"))), str(cur.get("outcome")), str(prop.get("outcome")), cur.get("outcome") != prop.get("outcome") or cur_amount != prop_amount, cur_amount, prop_amount, prop_amount - cur_amount))
        return tuple(reports)
