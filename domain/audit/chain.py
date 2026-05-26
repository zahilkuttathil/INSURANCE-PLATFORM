"""Decision audit-chain builder and verifier."""
from __future__ import annotations

import hashlib
import json
from typing import Any, Iterable

from domain.rules import RuleResult

from .decision_record import DecisionRecord


def hash_inputs(inputs: Any) -> str:
    """Return a stable SHA-256 hash for rule inputs."""
    payload = json.dumps(inputs, sort_keys=True, default=str, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


class DecisionChain:
    """Append-only in-memory SHA-256 chain for rule decision provenance."""

    def __init__(self, records: Iterable[DecisionRecord] | None = None) -> None:
        self.records = list(records or [])

    @property
    def head_hash(self) -> str | None:
        return self.records[-1].record_hash if self.records else None

    def append(self, result: RuleResult, inputs: Any, cited_sources: list[str] | None = None, rule_version: str = "1.0") -> DecisionRecord:
        record = DecisionRecord(
            rule_id=result.rule_id,
            rule_version=rule_version,
            inputs_hash=hash_inputs(inputs),
            outcome=result.decision.value,
            reasoning=result.reason,
            cited_sources=cited_sources or [],
            previous_hash=self.head_hash,
        )
        self.records.append(record)
        return record

    def verify(self) -> bool:
        previous = None
        for record in self.records:
            if record.previous_hash != previous:
                return False
            if record.record_hash != record.compute_hash():
                return False
            previous = record.record_hash
        return True
