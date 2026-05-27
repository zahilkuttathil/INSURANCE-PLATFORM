"""Compliance scorecard generation for claim decisions."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable

from domain.rules import Decision, RulesEngine, RuleResult
from .frameworks import FRAMEWORKS, ComplianceFramework
from .mapper import ControlMapping, map_rule


@dataclass(frozen=True)
class ControlEvaluation:
    framework: ComplianceFramework
    control_id: str
    rule_id: str
    outcome: str
    reason: str


@dataclass(frozen=True)
class ComplianceScorecard:
    claim_id: str
    controls_evaluated: list[ControlEvaluation] = field(default_factory=list)
    framework_versions: dict[str, str] = field(default_factory=dict)

    @property
    def summary(self) -> dict[str, int]:
        counts = {"pass": 0, "fail": 0, "warn": 0}
        for item in self.controls_evaluated:
            counts[item.outcome] = counts.get(item.outcome, 0) + 1
        return counts

    @property
    def overall(self) -> str:
        counts = self.summary
        if counts.get("fail", 0):
            return "fail"
        if counts.get("warn", 0):
            return "warn"
        return "pass"


class ComplianceScorecardGenerator:
    def __init__(self, engine: RulesEngine | None = None) -> None:
        self.engine = engine

    def generate(self, claim: object, results: Iterable[RuleResult] | None = None) -> ComplianceScorecard:
        evaluated = list(results if results is not None else (self.engine.evaluate(claim).results if self.engine else []))
        controls: list[ControlEvaluation] = []
        for result in evaluated:
            outcome = "fail" if result.decision == Decision.DENY else "warn" if result.decision == Decision.NEEDS_REVIEW else "pass"
            for mapping in map_rule(result.rule_id):
                controls.append(ControlEvaluation(mapping.framework, mapping.control_id, result.rule_id, outcome, result.reason))
        versions = {fw.value: info.version for fw, info in FRAMEWORKS.items() if any(c.framework == fw for c in controls)}
        return ComplianceScorecard(str(getattr(claim, 'claim_id', getattr(claim, 'application_id', 'unknown'))), controls, versions)
