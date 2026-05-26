"""Property ACV/RCV settlement rule."""
from __future__ import annotations

from decimal import Decimal
from typing import Any

from ..base import Decision, Rule, RuleCategory, RuleResult
from ..utils import amount, get_value


class ReplacementCostRule(Rule):
    """Calculate ACV vs replacement-cost value based on policy settlement terms.

    Source: ISO property loss settlement provisions distinguish actual cash value (ACV)
    from replacement cost value (RCV), usually replacement cost less depreciation for ACV.
    """

    rule_id = "PROP-RCV-001"
    category = RuleCategory.PAYMENT
    priority = 40

    def evaluate(self, claim: Any) -> RuleResult:
        policy_type = str(get_value(claim, "policy_type", "ACV")).upper()
        replacement = amount(get_value(claim, "replacement_cost", 0))
        depreciation = amount(get_value(claim, "depreciation", 0))
        acv = max(Decimal("0"), replacement - depreciation)
        payable = replacement if policy_type == "RCV" else acv
        return RuleResult(Decision.ALLOW, f"Calculated {policy_type} property settlement", self.rule_id, self.category, metadata={"policy_type": policy_type, "acv": str(acv.quantize(Decimal('0.01'))), "payable_amount": str(payable.quantize(Decimal('0.01')))})
