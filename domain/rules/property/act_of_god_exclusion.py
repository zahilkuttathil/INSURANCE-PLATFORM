"""Property act-of-God/catastrophe exclusion rule."""
from __future__ import annotations

from typing import Any

from ..base import Decision, Rule, RuleCategory, RuleResult
from ..utils import get_value


class ActOfGodExclusionRule(Rule):
    """Deny excluded natural peril losses absent an endorsement.

    Source: ISO homeowners/commercial property policy forms commonly exclude or sublimit
    flood/earth movement unless specifically endorsed.
    """

    rule_id = "PROP-AOG-001"
    category = RuleCategory.COVERAGE
    priority = 30

    def __init__(self, excluded_causes: set[str] | None = None) -> None:
        self.excluded_causes = excluded_causes or {"flood", "earthquake", "earth_movement"}

    def evaluate(self, claim: Any) -> RuleResult:
        cause = str(get_value(claim, "loss_cause", "")).lower()
        endorsements = {str(e).lower() for e in (get_value(claim, "endorsements", []) or [])}
        if cause in self.excluded_causes and cause not in endorsements:
            return RuleResult(Decision.DENY, f"Act-of-God peril excluded without endorsement: {cause}", self.rule_id, self.category, metadata={"loss_cause": cause})
        return RuleResult(Decision.ALLOW, "No act-of-God exclusion applies", self.rule_id, self.category, metadata={"loss_cause": cause})
