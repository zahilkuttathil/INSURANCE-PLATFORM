"""Life insurance contestability rule.

Reference: Canadian Insurance Companies Act s.165 (incontestability
after two years); most U.S. state statutes mirror this with a two-year
contestability period from policy issue. Within that window, the
insurer may investigate material misrepresentations and deny.
"""
from __future__ import annotations

from datetime import timedelta
from typing import Any

from ..base import Decision, Rule, RuleCategory, RuleResult


# Two years = 730 days (ignores leap-day for simplicity; matches industry practice
# of "anniversary of policy issue").
CONTESTABILITY_WINDOW = timedelta(days=365 * 2)


class ContestabilityRule(Rule):
    """If date_of_death is within 2 years of policy_issue_date, mark for SIU review.

    Source: Canadian Insurance Companies Act s.165 and common two-year contestability clauses.
    """

    rule_id = "LIFE-CONTEST-001"
    category = RuleCategory.COMPLIANCE
    priority = 5

    def applies_to(self, claim: Any) -> bool:
        return hasattr(claim, "policy_issue_date") and hasattr(claim, "death_certificate")

    def evaluate(self, claim: Any) -> RuleResult:
        dod = claim.death_certificate.date_of_death
        issue = claim.policy_issue_date
        delta = dod - issue
        within_window = delta < CONTESTABILITY_WINDOW
        meta = {
            "days_since_issue": delta.days,
            "policy_issue_date": str(issue),
            "date_of_death": str(dod),
        }
        if within_window:
            # Within the contestability window → not auto-deny, but mandatory
            # investigation. Suicide is the one place statute usually allows
            # outright denial.
            if claim.death_certificate.manner_of_death.value == "suicide":
                return RuleResult(
                    Decision.DENY,
                    "Death by suicide within 2-year contestability window",
                    self.rule_id, self.category, metadata=meta,
                )
            return RuleResult(
                Decision.NEEDS_REVIEW,
                f"Death within 2-year contestability window ({delta.days} days from issue)",
                self.rule_id, self.category, metadata=meta,
            )
        return RuleResult(
            Decision.ALLOW,
            "Outside contestability window",
            self.rule_id, self.category, metadata=meta,
        )
