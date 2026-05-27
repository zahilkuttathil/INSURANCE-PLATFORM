"""NCCI bundling edits (stub).

CMS National Correct Coding Initiative (NCCI) Procedure-to-Procedure
edits prohibit billing certain CPT pairs together unless an appropriate
modifier (e.g. 59) is appended. This is a stub with a small example
edit list; production code loads the full NCCI tables.
"""
from __future__ import annotations

from typing import Any, Set, Tuple

from ..base import Decision, Rule, RuleCategory, RuleResult


# Example NCCI Column 1 / Column 2 pairs. Real table has >1M entries.
_SAMPLE_EDITS: Set[Tuple[str, str]] = {
    ("99213", "99214"),  # E/M same-day
    ("11042", "97597"),  # debridement bundles
}


class NCCIBundlingRule(Rule):
    """Flag CMS NCCI procedure-to-procedure edit pairs without an override modifier.

    Source: CMS National Correct Coding Initiative PTP edit tables.
    """

    rule_id = "MED-NCCI-001"
    category = RuleCategory.BUNDLING
    priority = 25
    jurisdictions = {"US"}
    explanation_template_id = "ncci"

    def applies_to(self, claim: Any) -> bool:
        return hasattr(claim, "service_lines")

    def evaluate(self, claim: Any) -> RuleResult:
        codes = []
        modifiers_by_code = {}
        for line in claim.service_lines:
            c = getattr(line, "cpt_hcpcs_code", None) or getattr(line, "cpt_code", None)
            if c:
                codes.append(c)
                modifiers_by_code[c] = set(getattr(line, "modifiers", []) or [])
        found = []
        code_set = set(codes)
        for a, b in _SAMPLE_EDITS:
            if a in code_set and b in code_set:
                if "59" in modifiers_by_code.get(a, set()) or "59" in modifiers_by_code.get(b, set()):
                    continue
                found.append((a, b))
        if found:
            return RuleResult(
                Decision.NEEDS_REVIEW,
                f"NCCI bundling pairs without override modifier: {found}",
                self.rule_id,
                self.category,
                metadata={"pairs": found},
            )
        return RuleResult(
            Decision.ALLOW,
            "No NCCI bundling conflicts",
            self.rule_id,
            self.category,
        )
