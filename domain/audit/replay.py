"""Deterministic replay of an audited decision."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from domain.audit.chain import hash_inputs
from domain.rules import RuleExecutionResult, RulesEngine


@dataclass(frozen=True)
class ReplayResult:
    reproduced: bool
    expected_outcome: str
    actual_outcome: str
    expected_inputs_hash: str | None
    actual_inputs_hash: str
    details: str
    execution: RuleExecutionResult


class DecisionReplayer:
    def __init__(self, engine: RulesEngine) -> None:
        self.engine = engine

    def replay(self, audit_entry: Any, claim: Any) -> ReplayResult:
        expected = self._value(audit_entry, "outcome", default="")
        expected_hash = self._value(audit_entry, "inputs_hash", default=None)
        execution = self.engine.evaluate(claim)
        actual = execution.overall.value
        actual_hash = hash_inputs(claim.model_dump(mode="json") if hasattr(claim, "model_dump") else claim)
        reproduced = expected == actual and (expected_hash is None or expected_hash == actual_hash)
        detail = "deterministic reproduction verified" if reproduced else "replay diverged from audit entry"
        return ReplayResult(reproduced, expected, actual, expected_hash, actual_hash, detail, execution)

    def _value(self, obj: Any, name: str, default: Any = None) -> Any:
        if isinstance(obj, dict):
            return obj.get(name, default)
        return getattr(obj, name, default)
