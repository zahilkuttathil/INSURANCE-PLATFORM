"""Automotive total-loss threshold rule."""
from __future__ import annotations

from decimal import Decimal
from typing import Any

from ..base import Decision, Rule, RuleCategory, RuleResult
from ..utils import amount, get_value


class TotalLossThresholdRule(Rule):
    """Declare total loss when repair damage exceeds 75% of actual cash value.

    Source: Common U.S./Canadian auto physical-damage claims practice and state total-loss
    threshold statutes often using actual cash value percentage tests.
    """

    rule_id = "AUTO-TL-001"
    category = RuleCategory.COVERAGE
    priority = 30
    explanation_template_id = "auto_total_loss"

    def evaluate(self, claim: Any) -> RuleResult:
        damage = amount(get_value(claim, "damage_estimate", 0))
        acv = amount(get_value(claim, "actual_cash_value", 0))
        ratio = Decimal("0") if acv == 0 else (damage / acv).quantize(Decimal("0.0001"))
        if acv > 0 and ratio >= Decimal("0.75"):
            return RuleResult(Decision.NEEDS_REVIEW, f"Vehicle meets total-loss threshold at {ratio}", self.rule_id, self.category, metadata={"damage_ratio": str(ratio), "total_loss": True})
        return RuleResult(Decision.ALLOW, f"Vehicle repairable under total-loss threshold at {ratio}", self.rule_id, self.category, metadata={"damage_ratio": str(ratio), "total_loss": False})
