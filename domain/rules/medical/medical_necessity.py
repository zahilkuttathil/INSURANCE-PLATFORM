"""Medical necessity rule.

CMS National Coverage Determinations and most private payer policies
require an ICD-10-CM diagnosis to support each CPT/HCPCS line. Lines
with no diagnosis pointers are routed to clinical review.
"""
from __future__ import annotations

from typing import Any

from ..base import Decision, Rule, RuleCategory, RuleResult


class MedicalNecessityRule(Rule):
    """Flag service lines that lack any supporting diagnosis pointer.

    Source: CMS National Coverage Determinations and payer medical-necessity policies.
    """

    rule_id = "MED-NEC-001"
    category = RuleCategory.MEDICAL_NECESSITY
    priority = 30

    def applies_to(self, claim: Any) -> bool:
        return hasattr(claim, "service_lines") and hasattr(claim, "diagnosis_codes")

    def evaluate(self, claim: Any) -> RuleResult:
        offenders = []
        for line in claim.service_lines:
            pointers = getattr(line, "diagnosis_pointers", None)
            if pointers is not None and len(pointers) == 0:
                offenders.append(line.line_number)
        if offenders:
            return RuleResult(
                Decision.NEEDS_REVIEW,
                f"Service lines lack diagnosis support: {offenders}",
                self.rule_id,
                self.category,
                metadata={"line_numbers": offenders},
            )
        return RuleResult(
            Decision.ALLOW,
            "All service lines tied to a diagnosis",
            self.rule_id,
            self.category,
        )
