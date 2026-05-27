"""Out-of-pocket maximum rule.

Per the ACA and most Canadian group plans, once the member's YTD OOP
hits the plan maximum, the plan covers 100 % of allowed amounts.
"""
from __future__ import annotations

from decimal import Decimal
from typing import Any

from ..base import Decision, Rule, RuleCategory, RuleResult


class OutOfPocketMaxRule(Rule):
    """Cap member cost sharing after the annual OOP maximum is met.

    Source: ACA annual limitation on cost sharing and group plan Summary of Benefits.
    """

    rule_id = "PAY-OOP-001"
    category = RuleCategory.PAYMENT
    priority = 70

    def __init__(self, oop_max: Decimal, ytd_oop: Decimal = Decimal("0")) -> None:
        self.oop_max = oop_max
        self.ytd_oop = ytd_oop

    def evaluate(self, claim: Any) -> RuleResult:
        capped = self.ytd_oop >= self.oop_max
        return RuleResult(
            Decision.ALLOW,
            "OOP max already met; plan pays 100%" if capped else "Within OOP max",
            self.rule_id, self.category,
            metadata={"ytd_oop": str(self.ytd_oop), "oop_max": str(self.oop_max), "oop_capped": capped},
        )
