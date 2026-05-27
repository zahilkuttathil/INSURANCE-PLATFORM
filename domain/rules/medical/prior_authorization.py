"""Prior authorization medical-necessity gate."""
from __future__ import annotations

from typing import Any

from ..base import Decision, Rule, RuleCategory, RuleResult
from ..utils import code, get_value, lines


class PriorAuthRequiredRule(Rule):
    """Deny services requiring PA when no authorization is on file.

    Source: CMS Medicare Managed Care Manual prior authorization concepts and
    commercial payer utilization-management policies requiring documented prior authorization.
    """

    rule_id = "MED-PA-001"
    category = RuleCategory.MEDICAL_NECESSITY
    priority = 18
    hard_deny = True
    explanation_template_id = "prior_auth"

    def __init__(self, required_codes: set[str] | None = None) -> None:
        self.required_codes = required_codes or {"70553", "27447", "J3490"}

    def applies_to(self, claim: Any) -> bool:
        return bool(lines(claim))

    def evaluate(self, claim: Any) -> RuleResult:
        auth = get_value(claim, "prior_authorization_number") or get_value(claim, "prior_auth_number")
        missing = [c for c in (code(line) for line in lines(claim)) if c in self.required_codes]
        if missing and not auth:
            return RuleResult(Decision.DENY, f"Prior authorization required but absent for {missing}", self.rule_id, self.category, metadata={"codes": missing})
        return RuleResult(Decision.ALLOW, "Prior authorization requirements satisfied", self.rule_id, self.category, metadata={"checked_codes": missing})
