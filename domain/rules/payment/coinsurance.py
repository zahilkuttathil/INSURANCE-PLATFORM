"""Coinsurance split rule.

Plan pays (1 - coinsurance_pct) of allowed; member pays coinsurance_pct
after deductible. Default 20 % member share is typical for medical PPO.
"""
from __future__ import annotations

from decimal import Decimal
from typing import Any

from ..base import Decision, Rule, RuleCategory, RuleResult


class CoinsuranceRule(Rule):
    """Split allowed amounts by plan coinsurance.

    Source: Plan Summary of Benefits coinsurance provisions; ACA cost-sharing terminology.
    """

    rule_id = "PAY-COINS-001"
    category = RuleCategory.PAYMENT
    priority = 60

    def __init__(self, member_coinsurance_pct: Decimal = Decimal("0.20")) -> None:
        self.member_coinsurance_pct = member_coinsurance_pct

    def evaluate(self, claim: Any) -> RuleResult:
        billed = Decimal(claim.total_billed.amount)
        member_share = (billed * self.member_coinsurance_pct).quantize(Decimal("0.01"))
        plan_share = (billed - member_share).quantize(Decimal("0.01"))
        return RuleResult(
            Decision.ALLOW,
            f"Coinsurance: member {member_share}, plan {plan_share}",
            self.rule_id, self.category,
            metadata={"member_share": str(member_share), "plan_share": str(plan_share)},
        )
