"""Audit chain integrity checks for compliance attestations."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from .decision_record import DecisionRecord


@dataclass(frozen=True)
class IntegrityResult:
    valid: bool
    checked_records: int
    errors: tuple[str, ...]
    head_hash: str | None


class AuditIntegrityChecker:
    def verify(self, records: Iterable[DecisionRecord | dict]) -> IntegrityResult:
        previous = None
        errors: list[str] = []
        normalized = [r if isinstance(r, DecisionRecord) else DecisionRecord(**r) for r in records]
        for idx, record in enumerate(normalized):
            if record.previous_hash != previous:
                errors.append(f"record[{idx}] previous_hash mismatch")
            if record.record_hash != record.compute_hash():
                errors.append(f"record[{idx}] record_hash mismatch")
            previous = record.record_hash
        return IntegrityResult(not errors, len(normalized), tuple(errors), previous)


verify_audit_chain = AuditIntegrityChecker().verify
