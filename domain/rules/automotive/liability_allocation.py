"""Automotive comparative-negligence liability allocation."""
from __future__ import annotations

from decimal import Decimal
from typing import Any

from ..base import Decision, Rule, RuleCategory, RuleResult
from ..utils import amount, get_value


class LiabilityAllocationRule(Rule):
    """Calculate payable damages under pure comparative negligence.

    Source: Pure comparative negligence auto-liability frameworks allocate recovery by
    reducing damages in proportion to claimant fault.
    """

    rule_id = "AUTO-LIAB-001"
    category = RuleCategory.PAYMENT
    priority = 35

    def evaluate(self, claim: Any) -> RuleResult:
        damages = amount(get_value(claim, "total_damages", None) or get_value(claim, "total_billed", 0))
        fault = Decimal(str(get_value(claim, "claimant_fault_pct", 0)))
        if fault > 1:
            fault = fault / Decimal("100")
        payable = damages * max(Decimal("0"), Decimal("1") - fault)
        return RuleResult(Decision.ALLOW, "Allocated liability by comparative negligence", self.rule_id, self.category, metadata={"claimant_fault_pct": str(fault), "payable_amount": str(payable.quantize(Decimal('0.01')))})
