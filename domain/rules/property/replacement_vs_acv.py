from __future__ import annotations
from datetime import date
from decimal import Decimal
from typing import Any
from domain.rules.base import Decision, Rule, RuleCategory, RuleResult
from domain.rules.utils import amount, code, get_value, lines


POLICY_SETTLEMENT_TYPES = {
    'HO3-RCV': 'RCV',
    'HO5-RCV': 'RCV',
    'DP1-ACV': 'ACV',
    'COMM-ACV': 'ACV',
}

class ReplacementVsACVRule(Rule):
    """Determine replacement-cost versus actual-cash-value settlement using a formal policy lookup.

    Sources: ISO homeowners/property loss settlement forms and ACORD property claims data standards.
    """
    rule_id = "PROP-ACV-002"
    category = RuleCategory.PAYMENT
    priority = 39

    def evaluate(self, claim: Any) -> RuleResult:
        policy_form = str(get_value(claim, 'policy_form', get_value(claim, 'policy_type', 'DP1-ACV'))).upper()
        settlement = POLICY_SETTLEMENT_TYPES.get(policy_form)
        if settlement is None:
            return RuleResult(Decision.NEEDS_REVIEW, "Unknown policy form for ACV/RCV settlement lookup", self.rule_id, self.category)
        replacement = amount(get_value(claim, 'replacement_cost', get_value(claim, 'total_billed', 0)))
        depreciation = amount(get_value(claim, 'depreciation', 0))
        payable = replacement if settlement == 'RCV' else max(Decimal('0'), replacement - depreciation)
        return RuleResult(Decision.ALLOW, f"{settlement} settlement selected from policy form lookup", self.rule_id, self.category, {'settlement_type': settlement, 'payable_amount': str(payable.quantize(Decimal('0.01')))})
