"""Rules engine entry point."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, List

from .base import Decision, Rule, RuleResult


@dataclass
class RuleExecutionResult:
    """Aggregated result of running an engine over one claim/application."""

    overall: Decision
    results: List[RuleResult] = field(default_factory=list)

    @property
    def denials(self) -> List[RuleResult]:
        return [r for r in self.results if r.decision == Decision.DENY]

    @property
    def review_flags(self) -> List[RuleResult]:
        return [r for r in self.results if r.decision == Decision.NEEDS_REVIEW]


class RulesEngine:
    """Ordered rule executor with short-circuit on hard-deny."""

    def __init__(self) -> None:
        self._rules: List[Rule] = []

    def register_rule(self, rule: Rule) -> "RulesEngine":
        self._rules.append(rule)
        self._rules.sort(key=lambda r: r.priority)
        return self

    @property
    def rules(self) -> List[Rule]:
        return list(self._rules)

    def evaluate(self, claim: Any) -> RuleExecutionResult:
        results: List[RuleResult] = []
        overall = Decision.ALLOW
        for rule in self._rules:
            if not rule.applies_to(claim):
                continue
            res = rule.evaluate(claim)
            results.append(res)
            if res.decision == Decision.DENY:
                overall = Decision.DENY
                if rule.hard_deny:
                    break
            elif res.decision == Decision.NEEDS_REVIEW and overall == Decision.ALLOW:
                overall = Decision.NEEDS_REVIEW
        return RuleExecutionResult(overall=overall, results=results)
