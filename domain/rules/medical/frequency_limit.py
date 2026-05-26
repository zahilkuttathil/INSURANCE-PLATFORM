"""Benefit frequency-limit rule."""
from __future__ import annotations

from typing import Any

from ..base import Decision, Rule, RuleCategory, RuleResult
from ..utils import code, get_value, lines, service_year


class FrequencyLimitRule(Rule):
    """Deny preventive services exceeding plan frequency limits.

    Source: CMS preventive-service frequency policies and commercial Summary of Benefits
    annual preventive exam limits.
    """

    rule_id = "MED-FREQ-001"
    category = RuleCategory.COVERAGE
    priority = 20

    def __init__(self, limited_codes: set[str] | None = None, annual_limit: int = 1) -> None:
        self.limited_codes = limited_codes or {"99395", "99396", "99397"}
        self.annual_limit = annual_limit

    def applies_to(self, claim: Any) -> bool:
        return bool(lines(claim))

    def evaluate(self, claim: Any) -> RuleResult:
        counts: dict[tuple[str, int], int] = {}
        for line in list(get_value(claim, "claim_history", []) or []) + lines(claim):
            c, y = code(line), service_year(line)
            if c in self.limited_codes and y:
                counts[(c, y)] = counts.get((c, y), 0) + 1
        exceeded = {f"{c}:{y}": n for (c, y), n in counts.items() if n > self.annual_limit}
        if exceeded:
            return RuleResult(Decision.DENY, f"Frequency limit exceeded: {exceeded}", self.rule_id, self.category, metadata={"exceeded": exceeded})
        return RuleResult(Decision.ALLOW, "Frequency limits within plan maximums", self.rule_id, self.category, metadata={"counts": {f"{k[0]}:{k[1]}": v for k, v in counts.items()}})
