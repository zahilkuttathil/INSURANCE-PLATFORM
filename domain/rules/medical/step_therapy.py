from __future__ import annotations
from datetime import date
from decimal import Decimal
from typing import Any
from domain.rules.base import Decision, Rule, RuleCategory, RuleResult
from domain.rules.utils import amount, code, get_value, lines


class StepTherapyRule(Rule):
    """Require lower-cost clinically appropriate alternatives before higher-cost therapy.

    Sources: CMS Medicare Part D step therapy utilization management guidance, FDA labeling,
    and plan formulary prior-authorization standards.
    """
    rule_id = "MED-STEP-001"
    category = RuleCategory.MEDICAL_NECESSITY
    priority = 24
    HIGH_COST_CODES = {"J3490", "J3590", "C9399", "BIOLOGIC"}

    def evaluate(self, claim: Any) -> RuleResult:
        requested = {str(code(line) or get_value(line, 'drug_code', '')).upper() for line in lines(claim)} or {str(get_value(claim, 'requested_drug', '')).upper()}
        if requested & self.HIGH_COST_CODES and not get_value(claim, 'step_therapy_completed', False) and not get_value(claim, 'contraindication_to_alternative', False):
            return RuleResult(Decision.NEEDS_REVIEW, "Step therapy required before high-cost alternative", self.rule_id, self.category, {'source': 'CMS Part D UM / FDA label'})
        return RuleResult(Decision.ALLOW, "Step therapy satisfied or not applicable", self.rule_id, self.category)
