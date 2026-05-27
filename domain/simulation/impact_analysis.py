"""Financial impact analysis for rule-change simulations."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from .replay import DiffReport


@dataclass(frozen=True)
class ImpactSummary:
    scenarios: int
    changed_decisions: int
    approvals_lost: int
    approvals_gained: int
    total_financial_delta: float
    average_delta: float


class ImpactAnalyzer:
    def summarize(self, reports: Iterable[DiffReport]) -> ImpactSummary:
        rows = tuple(reports)
        changed = [r for r in rows if r.changed]
        approvals_lost = sum(1 for r in changed if r.current_outcome == "allow" and r.proposed_outcome != "allow")
        approvals_gained = sum(1 for r in changed if r.current_outcome != "allow" and r.proposed_outcome == "allow")
        total = sum(r.financial_delta for r in rows)
        return ImpactSummary(len(rows), len(changed), approvals_lost, approvals_gained, total, total / len(rows) if rows else 0.0)
