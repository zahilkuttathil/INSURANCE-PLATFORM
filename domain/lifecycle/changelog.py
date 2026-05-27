"""Rule changelog with rationale, effective dates, and source citations."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from enum import Enum


class ChangeType(str, Enum):
    ADDITION = "addition"
    MODIFICATION = "modification"
    DEPRECATION = "deprecation"


@dataclass(frozen=True)
class RuleChange:
    rule_id: str
    version: str
    change_type: ChangeType
    rationale: str
    effective_date: date
    source_citations: tuple[str, ...]
    author: str = "domain-governance"
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class RuleChangelog:
    def __init__(self) -> None:
        self._changes: list[RuleChange] = []

    def record(self, change: RuleChange) -> RuleChange:
        if not change.rationale:
            raise ValueError("rule changes require rationale")
        if not change.source_citations:
            raise ValueError("rule changes require source citations")
        self._changes.append(change)
        return change

    def history(self, rule_id: str | None = None) -> tuple[RuleChange, ...]:
        rows = self._changes if rule_id is None else [c for c in self._changes if c.rule_id == rule_id]
        return tuple(sorted(rows, key=lambda c: (c.effective_date, c.created_at)))
