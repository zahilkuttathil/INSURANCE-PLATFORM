"""HIPAA minimum necessary audit rule."""
from __future__ import annotations

from typing import Any

from ..base import Decision, Rule, RuleCategory, RuleResult
from ..utils import get_value


class HIPAAMinimumNecessaryRule(Rule):
    """Audit over-disclosure against the HIPAA minimum necessary standard.

    Source: HIPAA Privacy Rule, 45 CFR 164.502(b) and 164.514(d), minimum necessary
    use/disclosure requirements.
    """

    rule_id = "COMP-HIPAA-001"
    category = RuleCategory.COMPLIANCE
    priority = 80
    jurisdictions = {"US"}
    explanation_template_id = "hipaa_minimum"

    def evaluate(self, claim: Any) -> RuleResult:
        disclosed = set(get_value(claim, "disclosed_fields", []) or [])
        allowed = set(get_value(claim, "minimum_necessary_fields", []) or [])
        excessive = sorted(disclosed - allowed) if allowed else []
        if excessive:
            return RuleResult(Decision.NEEDS_REVIEW, f"Potential HIPAA over-disclosure: {excessive}", self.rule_id, self.category, metadata={"excessive_fields": excessive})
        return RuleResult(Decision.ALLOW, "Disclosure appears minimum necessary", self.rule_id, self.category)
