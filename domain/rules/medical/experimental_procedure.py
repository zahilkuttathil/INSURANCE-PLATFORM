"""Experimental/investigational procedure exclusion."""
from __future__ import annotations

from typing import Any

from ..base import Decision, Rule, RuleCategory, RuleResult
from ..utils import code, lines


class ExperimentalProcedureRule(Rule):
    """Deny CPT/HCPCS codes classified as experimental or investigational.

    Source: Typical evidence-of-coverage medical policy exclusions and CMS local coverage
    determination concepts for non-covered investigational services.
    """

    rule_id = "MED-EXP-001"
    category = RuleCategory.COVERAGE
    priority = 16
    hard_deny = True
    explanation_template_id = "experimental"

    def __init__(self, experimental_codes: set[str] | None = None) -> None:
        self.experimental_codes = experimental_codes or {"0019T", "0054T", "C9760"}

    def applies_to(self, claim: Any) -> bool:
        return bool(lines(claim))

    def evaluate(self, claim: Any) -> RuleResult:
        found = [c for c in (code(line) for line in lines(claim)) if c in self.experimental_codes]
        if found:
            return RuleResult(Decision.DENY, f"Experimental procedure not covered: {found}", self.rule_id, self.category, metadata={"codes": found})
        return RuleResult(Decision.ALLOW, "No experimental procedures detected", self.rule_id, self.category)
