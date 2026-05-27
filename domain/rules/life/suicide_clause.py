from __future__ import annotations
from datetime import date
from decimal import Decimal
from typing import Any
from domain.rules.base import Decision, Rule, RuleCategory, RuleResult
from domain.rules.utils import amount, code, get_value, lines


class SuicideClauseRule(Rule):
    """Apply the standard two-year life insurance suicide exclusion period.

    Sources: NAIC life insurance policy model provisions and common Canadian/U.S. statutory suicide clauses.
    """
    rule_id = "LIFE-SUICIDE-001"
    category = RuleCategory.COMPLIANCE
    priority = 11
    hard_deny = True

    def evaluate(self, claim: Any) -> RuleResult:
        issue = get_value(claim, 'policy_issue_date')
        cert = get_value(claim, 'death_certificate', {})
        dod = get_value(cert, 'date_of_death')
        manner = str(get_value(cert, 'manner_of_death', get_value(claim, 'manner_of_death', ''))).lower()
        if hasattr(manner, 'value'):
            manner = manner.value
        if issue and dod and 'suicide' in manner and (dod - issue).days < 730:
            return RuleResult(Decision.DENY, "Death by suicide within two-year exclusion period", self.rule_id, self.category)
        return RuleResult(Decision.ALLOW, "Suicide exclusion not triggered", self.rule_id, self.category)
