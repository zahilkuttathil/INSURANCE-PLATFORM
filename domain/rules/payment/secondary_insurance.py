"""Coordination of benefits payment rule."""
from __future__ import annotations

from decimal import Decimal
from typing import Any

from ..base import Decision, Rule, RuleCategory, RuleResult
from ..utils import amount, get_value


class CoordinationOfBenefitsRule(Rule):
    """Deduct primary payer payment before secondary liability is calculated.

    Source: NAIC coordination-of-benefits model regulation and standard secondary-payer
    adjudication practice.
    """

    rule_id = "PAY-COB-001"
    category = RuleCategory.PAYMENT
    priority = 48

    def evaluate(self, claim: Any) -> RuleResult:
        total = amount(get_value(claim, "allowed_amount", None) or get_value(claim, "total_billed"))
        primary_paid = amount(get_value(claim, "primary_payer_paid", 0))
        liability = max(Decimal("0"), total - primary_paid)
        return RuleResult(Decision.ALLOW, "Coordinated benefits with primary payer", self.rule_id, self.category, metadata={"primary_paid": str(primary_paid), "secondary_liability": str(liability.quantize(Decimal('0.01')))})
