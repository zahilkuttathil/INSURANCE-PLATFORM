from __future__ import annotations
from datetime import date
from decimal import Decimal
from typing import Any
from domain.rules.base import Decision, Rule, RuleCategory, RuleResult
from domain.rules.utils import amount, code, get_value, lines


class MaterialMisrepresentationRule(Rule):
    """Refer material application misrepresentation inside the contestability period.

    Sources: NAIC model life policy contestability provisions and CLHIA claim review practice.
    """
    rule_id = "LIFE-MISREP-001"
    category = RuleCategory.COMPLIANCE
    priority = 12

    def evaluate(self, claim: Any) -> RuleResult:
        issue = get_value(claim, 'policy_issue_date')
        cert = get_value(claim, 'death_certificate', {})
        dod = get_value(cert, 'date_of_death', get_value(claim, 'claim_date'))
        material = bool(get_value(claim, 'material_misrepresentation', False) or get_value(claim, 'application_misrepresentation', False))
        if material and issue and dod and (dod - issue).days <= 730:
            return RuleResult(Decision.NEEDS_REVIEW, "Material misrepresentation identified within contestability period", self.rule_id, self.category)
        return RuleResult(Decision.ALLOW, "No actionable material misrepresentation in contestability period", self.rule_id, self.category)
