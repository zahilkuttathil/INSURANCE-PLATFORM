"""Duplicate billing detection.

Per CMS Medicare Claims Processing Manual Ch. 1 §80, the same provider
billing the same patient for the same CPT on the same date of service
is treated as a duplicate. We detect (cpt_hcpcs_code, service_date)
collisions within a single claim.
"""
from __future__ import annotations

from collections import Counter
from typing import Any

from ..base import Decision, Rule, RuleCategory, RuleResult


class DuplicateBillingRule(Rule):
    """Deny when the same CPT+DOS appears more than once on a claim.

    Source: CMS Medicare Claims Processing Manual duplicate-claim edits.
    """

    rule_id = "MED-DUP-001"
    category = RuleCategory.DUPLICATE_BILLING
    priority = 20
    hard_deny = False

    def applies_to(self, claim: Any) -> bool:
        return hasattr(claim, "service_lines")

    def evaluate(self, claim: Any) -> RuleResult:
        keys = []
        for line in claim.service_lines:
            code = (
                getattr(line, "cpt_hcpcs_code", None)
                or getattr(line, "cpt_code", None)
                or getattr(line, "cdt_code", None)
                or getattr(line, "hcpcs_code", None)
                or getattr(line, "revenue_code", None)
            )
            keys.append((code, line.service_date))
        counts = Counter(keys)
        dupes = [k for k, v in counts.items() if v > 1]
        if dupes:
            return RuleResult(
                Decision.DENY,
                f"Duplicate code/date combinations: {dupes}",
                self.rule_id,
                self.category,
                metadata={"duplicates": [{"code": c, "date": str(d)} for c, d in dupes]},
            )
        return RuleResult(
            Decision.ALLOW,
            "No duplicates detected",
            self.rule_id,
            self.category,
        )
