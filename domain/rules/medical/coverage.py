"""In-network coverage rule.

Plans commonly deny or down-pay out-of-network providers per the Member
Certificate of Coverage. Source: typical Canadian/US PPO/HMO contract
terms; HIPAA 837P billing provider field.
"""
from __future__ import annotations

from typing import Any

from ..base import Decision, Rule, RuleCategory, RuleResult


class InNetworkCoverageRule(Rule):
    """Deny if the billing/rendering provider is out-of-network.

    Source: Member Certificate of Coverage network participation terms.
    """

    rule_id = "MED-COV-001"
    category = RuleCategory.COVERAGE
    priority = 10
    hard_deny = False
    explanation_template_id = "in_network"

    def applies_to(self, claim: Any) -> bool:
        return hasattr(claim, "billing_provider") or hasattr(claim, "billing_facility")

    def evaluate(self, claim: Any) -> RuleResult:
        provider = getattr(claim, "billing_provider", None) or getattr(claim, "billing_facility", None)
        if provider is None:
            return RuleResult(
                Decision.NEEDS_REVIEW,
                "Could not identify billing provider",
                self.rule_id,
                self.category,
            )
        if not provider.in_network:
            return RuleResult(
                Decision.DENY,
                f"Provider {provider.name} is out-of-network",
                self.rule_id,
                self.category,
                metadata={"npi": provider.npi},
            )
        return RuleResult(
            Decision.ALLOW,
            "Provider is in-network",
            self.rule_id,
            self.category,
        )
