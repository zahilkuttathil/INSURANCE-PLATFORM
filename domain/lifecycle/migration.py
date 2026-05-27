"""Historical decision migration when governed rules change."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Callable, Iterable


class MigrationAction(str, Enum):
    REEVALUATE = "reevaluate"
    GRANDFATHER = "grandfather"


@dataclass(frozen=True)
class MigrationPlan:
    rule_id: str
    from_version: str
    to_version: str
    action: MigrationAction
    affected_decisions: int
    migrated: tuple[dict[str, Any], ...]


class RuleMigration:
    def plan(self, decisions: Iterable[dict[str, Any]], rule_id: str, from_version: str, to_version: str, action: MigrationAction | str = MigrationAction.REEVALUATE, evaluator: Callable[[dict[str, Any]], dict[str, Any]] | None = None) -> MigrationPlan:
        action = MigrationAction(action)
        migrated = []
        for decision in decisions:
            if decision.get("rule_id") != rule_id or str(decision.get("rule_version")) != from_version:
                continue
            row = dict(decision)
            row["migration_action"] = action.value
            row["target_rule_version"] = to_version
            if action == MigrationAction.REEVALUATE and evaluator:
                row["reevaluated"] = evaluator(row)
            else:
                row["grandfathered"] = action == MigrationAction.GRANDFATHER
            migrated.append(row)
        return MigrationPlan(rule_id, from_version, to_version, action, len(migrated), tuple(migrated))
