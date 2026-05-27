from __future__ import annotations
from datetime import date
from decimal import Decimal
from typing import Any
from domain.rules.base import Decision, Rule, RuleCategory, RuleResult
from domain.rules.utils import amount, code, get_value, lines


class ADAAccommodationRule(Rule):
    """Auto-process claims carrying an approved accessibility accommodation flag.

    Sources: Americans with Disabilities Act reasonable accommodation principles and HHS Section 1557 accessibility expectations.
    """
    rule_id = "COMP-ADA-001"
    category = RuleCategory.COMPLIANCE
    priority = 8

    def evaluate(self, claim: Any) -> RuleResult:
        if get_value(claim, 'accommodation_flag', False) or get_value(claim, 'ada_accommodation', False):
            return RuleResult(Decision.ALLOW, "Approved accommodation flag honored for expedited processing", self.rule_id, self.category, {'auto_process': True})
        return RuleResult(Decision.ALLOW, "No accommodation flag present", self.rule_id, self.category, {'auto_process': False})
