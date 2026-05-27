"""Rules engine entry point."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from time import perf_counter
from typing import Any, List

from domain.jurisdiction import DEFAULT_REGISTRY, JurisdictionRegistry
from domain.telemetry import RuleMetrics

from .base import Decision, Rule, RuleResult

_DEFAULT_JURISDICTION = object()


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
    """Ordered rule executor with jurisdiction, effective-dating, and telemetry."""

    def __init__(self, registry: JurisdictionRegistry | None = None, metrics: RuleMetrics | None = None) -> None:
        self._rules: List[Rule] = []
        self.registry = registry or DEFAULT_REGISTRY
        self._metrics = metrics or RuleMetrics()

    def register_rule(self, rule: Rule) -> "RulesEngine":
        self._rules.append(rule)
        self._rules.sort(key=lambda r: (r.priority, r.rule_id, r.version))
        return self

    @property
    def rules(self) -> List[Rule]:
        return list(self._rules)

    def metrics_snapshot(self) -> dict:
        return self._metrics.snapshot()

    def _evaluation_date(self, claim: Any, explicit: date | str | None = None) -> date:
        raw = explicit or getattr(claim, "evaluation_date", None) or getattr(claim, "claim_date", None) or date.today()
        if isinstance(raw, datetime):
            return raw.date()
        if isinstance(raw, date):
            return raw
        return date.fromisoformat(str(raw))

    def evaluate(self, claim: Any, jurisdiction: str | None | object = _DEFAULT_JURISDICTION, evaluation_date: date | str | None = None) -> RuleExecutionResult:
        results: List[RuleResult] = []
        overall = Decision.ALLOW
        eval_date = self._evaluation_date(claim, evaluation_date)
        claim_jurisdiction = getattr(claim, "jurisdiction", None)
        if claim_jurisdiction is None and isinstance(claim, dict):
            claim_jurisdiction = claim.get("jurisdiction")
        active_jurisdiction = claim_jurisdiction if jurisdiction is _DEFAULT_JURISDICTION else (claim_jurisdiction or jurisdiction)
        for rule in self._rules:
            if rule.deprecated or not rule.is_effective(eval_date):
                continue
            if active_jurisdiction and not self.registry.is_applicable(rule, active_jurisdiction):
                continue
            if not rule.applies_to(claim):
                continue
            start = perf_counter()
            res = rule.evaluate(claim)
            duration = perf_counter() - start
            self._metrics.observe(rule.rule_id, res.decision.value, duration)
            results.append(res)
            if res.decision == Decision.DENY:
                overall = Decision.DENY
                if rule.hard_deny:
                    break
            elif res.decision == Decision.NEEDS_REVIEW and overall == Decision.ALLOW:
                overall = Decision.NEEDS_REVIEW
        return RuleExecutionResult(overall=overall, results=results)
