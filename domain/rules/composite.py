"""Composite and predicate rules for chained adjudication logic."""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Any, Iterable, Literal

from .base import Decision, Rule, RuleCategory, RuleResult
from .utils import get_value

CompositeOperator = Literal["AND", "OR", "NOT"]


class CompositeRule(Rule):
    """Combine child rules with AND/OR/NOT logic.

    Source: deterministic claims-adjudication chaining patterns where compound
    policy predicates gate approval or escalation.
    """

    category = RuleCategory.COVERAGE
    priority = 50
    explanation_template_id = "generic"

    def __init__(
        self,
        rule_id: str,
        name: str,
        operator: CompositeOperator,
        rules: Iterable[Rule],
        success_decision: Decision = Decision.ALLOW,
        failure_decision: Decision = Decision.DENY,
        hard_deny: bool = False,
    ) -> None:
        self.rule_id = rule_id
        self.name = name
        self.operator = operator
        self.rules = list(rules)
        self.success_decision = success_decision
        self.failure_decision = failure_decision
        self.hard_deny = hard_deny

    def evaluate(self, claim: Any) -> RuleResult:
        child_results = [rule.evaluate(claim) for rule in self.rules if rule.applies_to(claim)]
        truth_values = [result.decision == Decision.ALLOW for result in child_results]
        if self.operator == "AND":
            passed = all(truth_values) and len(truth_values) == len(self.rules)
        elif self.operator == "OR":
            passed = any(truth_values)
        elif self.operator == "NOT":
            passed = not (truth_values[0] if truth_values else False)
        else:  # pragma: no cover
            raise ValueError(f"unknown composite operator: {self.operator}")
        decision = self.success_decision if passed else self.failure_decision
        reason = f"{self.name} composite {'passed' if passed else 'failed'} using {self.operator}"
        return RuleResult(
            decision,
            reason,
            self.rule_id,
            self.category,
            metadata={"operator": self.operator, "child_results": [r.reason for r in child_results], "passed": passed},
        )


@dataclass
class FieldEqualsRule(Rule):
    """Predicate rule comparing a claim field to an expected value.

    Source: internal deterministic adjudication predicate used to encode plan-policy conditions.
    """

    field_name: str
    expected: Any = True
    rule_id: str = "PRED-EQ"
    category: RuleCategory = RuleCategory.COVERAGE

    def evaluate(self, claim: Any) -> RuleResult:
        actual = get_value(claim, self.field_name)
        passed = actual == self.expected
        return RuleResult(Decision.ALLOW if passed else Decision.DENY, f"{self.field_name}={actual!r}", self.rule_id, self.category)


@dataclass
class FieldThresholdRule(Rule):
    """Predicate rule comparing a numeric claim field to a threshold.

    Source: internal deterministic adjudication predicate used to encode numeric policy thresholds.
    """

    field_name: str
    threshold: Decimal | str | int | float
    op: Literal[">", ">=", "<", "<="] = ">="
    rule_id: str = "PRED-THRESHOLD"
    category: RuleCategory = RuleCategory.COVERAGE

    def evaluate(self, claim: Any) -> RuleResult:
        actual = Decimal(str(get_value(claim, self.field_name, 0)))
        threshold = Decimal(str(self.threshold))
        passed = {
            ">": actual > threshold,
            ">=": actual >= threshold,
            "<": actual < threshold,
            "<=": actual <= threshold,
        }[self.op]
        return RuleResult(Decision.ALLOW if passed else Decision.DENY, f"{self.field_name} {self.op} {threshold}: {actual}", self.rule_id, self.category, metadata={self.field_name: str(actual)})


def approve_network_auth_nonexperimental_rule() -> CompositeRule:
    return CompositeRule(
        "COMP-APPROVE-001",
        "Approve only if in-network, prior authorization present, and not experimental",
        "AND",
        [
            FieldEqualsRule("in_network", True, "PRED-IN-NETWORK"),
            FieldEqualsRule("prior_auth_present", True, "PRED-PRIOR-AUTH"),
            FieldEqualsRule("experimental", False, "PRED-NOT-EXPERIMENTAL"),
        ],
        success_decision=Decision.ALLOW,
        failure_decision=Decision.DENY,
    )


def total_loss_composite_rule() -> CompositeRule:
    return CompositeRule(
        "COMP-AUTO-TL-001",
        "Total loss if damage ratio exceeds 75 percent or airbag deployed",
        "OR",
        [
            FieldThresholdRule("damage_ratio", Decimal("0.75"), ">=", "PRED-DAMAGE-RATIO"),
            FieldEqualsRule("airbag_deployed", True, "PRED-AIRBAG"),
        ],
        success_decision=Decision.NEEDS_REVIEW,
        failure_decision=Decision.ALLOW,
    )
