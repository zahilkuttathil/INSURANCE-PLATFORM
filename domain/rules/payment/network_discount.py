"""In-network negotiated-rate payment rule."""
from __future__ import annotations

from decimal import Decimal
from typing import Any

from ..base import Decision, Rule, RuleCategory, RuleResult
from ..utils import amount, code, get_value, lines


class NetworkDiscountRule(Rule):
    """Apply contracted in-network discount/negotiated rate to allowed amount.

    Source: Provider participation agreements and HIPAA claim adjudication practice use
    contracted allowed amounts for in-network services.
    """

    rule_id = "PAY-NET-001"
    category = RuleCategory.PAYMENT
    priority = 45

    def __init__(self, default_discount: Decimal = Decimal("0.20"), negotiated_rates: dict[str, Decimal] | None = None) -> None:
        self.default_discount = default_discount
        self.negotiated_rates = negotiated_rates or {}

    def evaluate(self, claim: Any) -> RuleResult:
        billed = amount(get_value(claim, "total_billed"))
        allowed = Decimal("0")
        for line in lines(claim):
            c = code(line)
            line_billed = amount(get_value(line, "billed_amount"))
            allowed += Decimal(str(self.negotiated_rates.get(c, line_billed * (Decimal("1") - self.default_discount))))
        if not lines(claim):
            allowed = billed * (Decimal("1") - self.default_discount)
        return RuleResult(Decision.ALLOW, "Applied in-network negotiated rate", self.rule_id, self.category, metadata={"billed_amount": str(billed), "allowed_amount": str(allowed.quantize(Decimal('0.01')))})
