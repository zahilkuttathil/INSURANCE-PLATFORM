from __future__ import annotations
from datetime import date
from decimal import Decimal
from typing import Any
from domain.rules.base import Decision, Rule, RuleCategory, RuleResult
from domain.rules.utils import amount, code, get_value, lines


class GDPRMinimizationRule(Rule):
    """Flag collection of fields not necessary for the stated claim purpose.

    Source: GDPR Article 5(1)(c) data minimization and Article 25 data protection by default.
    """
    rule_id = "COMP-GDPR-001"
    category = RuleCategory.COMPLIANCE
    priority = 10
    ALLOWED = {'claim_id','claim_type','policy_number','member','total_billed','service_lines','diagnosis_codes','billing_provider','submitted_at','jurisdiction','claim_date'}
    SENSITIVE = {'ssn','passport_number','full_bank_account','genetic_test_result','unrelated_medical_history'}

    def evaluate(self, claim: Any) -> RuleResult:
        extras = set(get_value(claim, 'collected_fields', []) or [])
        if not extras and isinstance(claim, dict):
            extras = set(claim.keys()) - self.ALLOWED
        excessive = sorted((extras - self.ALLOWED) & self.SENSITIVE)
        if excessive or bool(get_value(claim, 'over_collected', False)):
            return RuleResult(Decision.NEEDS_REVIEW, f"GDPR minimization review for fields: {', '.join(excessive) or 'flagged collection'}", self.rule_id, self.category)
        return RuleResult(Decision.ALLOW, "Data collection appears minimized", self.rule_id, self.category)
