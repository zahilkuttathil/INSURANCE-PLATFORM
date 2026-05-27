from __future__ import annotations
from datetime import date
from decimal import Decimal
from typing import Any
from domain.rules.base import Decision, Rule, RuleCategory, RuleResult
from domain.rules.utils import amount, code, get_value, lines


class AMLLargeTransactionRule(Rule):
    """Flag covered cash-equivalent transactions at or above USD/CAD 10,000.

    Sources: FinCEN Bank Secrecy Act CTR/SAR guidance and FINTRAC suspicious transaction expectations.
    """
    rule_id = "COMP-AML-001"
    category = RuleCategory.COMPLIANCE
    priority = 9

    def evaluate(self, claim: Any) -> RuleResult:
        payment_method = str(get_value(claim, 'payment_method', get_value(claim, 'settlement_method', ''))).lower()
        total = amount(get_value(claim, 'total_billed', get_value(claim, 'amount', 0)))
        if payment_method in {'cash', 'cash_equivalent', 'money_order'} and total >= Decimal('10000'):
            return RuleResult(Decision.NEEDS_REVIEW, "AML/KYC review required for cash transaction >= 10,000", self.rule_id, self.category)
        return RuleResult(Decision.ALLOW, "AML large-cash threshold not triggered", self.rule_id, self.category)
