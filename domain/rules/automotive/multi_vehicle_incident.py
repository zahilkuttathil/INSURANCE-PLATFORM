from __future__ import annotations
from datetime import date
from decimal import Decimal
from typing import Any
from domain.rules.base import Decision, Rule, RuleCategory, RuleResult
from domain.rules.utils import amount, code, get_value, lines


class MultiVehicleAllocationRule(Rule):
    """Allocate payable loss across vehicles by liability percentage.

    Sources: NAIC Unfair Claims Settlement Practices model concepts and standard auto liability apportionment practice.
    """
    rule_id = "AUTO-MULTI-001"
    category = RuleCategory.PAYMENT
    priority = 35

    def evaluate(self, claim: Any) -> RuleResult:
        vehicles = list(get_value(claim, 'vehicles', []) or [])
        if len(vehicles) < 2:
            return RuleResult(Decision.ALLOW, "Single-vehicle incident; allocation not required", self.rule_id, self.category)
        total_liability = sum(Decimal(str(get_value(v, 'liability_percent', 0))) for v in vehicles)
        if total_liability != Decimal('100'):
            return RuleResult(Decision.NEEDS_REVIEW, "Multi-vehicle liability percentages must total 100", self.rule_id, self.category, {'total_liability': str(total_liability)})
        loss = amount(get_value(claim, 'total_billed', get_value(claim, 'loss_amount', 0)))
        allocations = {str(get_value(v, 'vehicle_id', i)): str((loss * Decimal(str(get_value(v, 'liability_percent', 0))) / Decimal('100')).quantize(Decimal('0.01'))) for i, v in enumerate(vehicles, 1)}
        return RuleResult(Decision.ALLOW, "Multi-vehicle liability allocated", self.rule_id, self.category, {'allocations': allocations})
