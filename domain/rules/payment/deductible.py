"""Deductible application rule.

Per typical plan Summary of Benefits — the member pays 100 % of allowed
amounts until the annual deductible is met. This rule does not deny;
it annotates the claim with how much applies to deductible.
"""
from __future__ import annotations

from decimal import Decimal
from typing import Any

from ..base import Decision, Rule, RuleCategory, RuleResult


class DeductibleRule(Rule):
    """Apply billed/allowed amounts to the member annual deductible.

    Source: Plan Summary of Benefits deductible provisions.
    """

    rule_id = "PAY-DED-001"
    category = RuleCategory.PAYMENT
    priority = 50

    def __init__(self, annual_deductible: Decimal, ytd_deductible_met: Decimal = Decimal("0")) -> None:
        self.annual_deductible = annual_deductible
        self.ytd_deductible_met = ytd_deductible_met

    def evaluate(self, claim: Any) -> RuleResult:
        billed = Decimal(claim.total_billed.amount)
        remaining = max(Decimal("0"), self.annual_deductible - self.ytd_deductible_met)
        applied = min(billed, remaining)
        return RuleResult(
            Decision.ALLOW,
            f"Applied {applied} to deductible",
            self.rule_id, self.category,
            metadata={
                "deductible_applied": str(applied),
                "deductible_remaining_after": str(remaining - applied),
            },
        )
