"""Rule approval workflow with approver attribution."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from enum import Enum

from .changelog import RuleChange


class RuleState(str, Enum):
    PROPOSED = "proposed"
    REVIEWED = "reviewed"
    APPROVED = "approved"
    EFFECTIVE = "effective"
    RETIRED = "retired"


@dataclass(frozen=True)
class Approval:
    approver: str
    role: str
    decision: str
    at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass
class GovernedRule:
    change: RuleChange
    state: RuleState = RuleState.PROPOSED
    approvals: list[Approval] = field(default_factory=list)


class GovernanceWorkflow:
    def __init__(self) -> None:
        self._items: dict[tuple[str, str], GovernedRule] = {}

    def propose(self, change: RuleChange) -> GovernedRule:
        item = GovernedRule(change)
        self._items[(change.rule_id, change.version)] = item
        return item

    def review(self, rule_id: str, version: str, reviewer: str) -> GovernedRule:
        item = self._get(rule_id, version)
        self._transition(item, {RuleState.PROPOSED}, RuleState.REVIEWED)
        item.approvals.append(Approval(reviewer, "reviewer", "reviewed"))
        return item

    def approve(self, rule_id: str, version: str, approver: str) -> GovernedRule:
        item = self._get(rule_id, version)
        self._transition(item, {RuleState.REVIEWED}, RuleState.APPROVED)
        item.approvals.append(Approval(approver, "approver", "approved"))
        return item

    def make_effective(self, rule_id: str, version: str, as_of: date | None = None) -> GovernedRule:
        item = self._get(rule_id, version)
        self._transition(item, {RuleState.APPROVED}, RuleState.EFFECTIVE)
        if as_of and as_of < item.change.effective_date:
            raise ValueError("cannot make rule effective before its effective_date")
        return item

    def retire(self, rule_id: str, version: str, approver: str) -> GovernedRule:
        item = self._get(rule_id, version)
        if item.state not in {RuleState.EFFECTIVE, RuleState.APPROVED}:
            raise ValueError("only approved/effective rules can be retired")
        item.state = RuleState.RETIRED
        item.approvals.append(Approval(approver, "approver", "retired"))
        return item

    def status(self, rule_id: str, version: str) -> GovernedRule:
        return self._get(rule_id, version)

    def _get(self, rule_id: str, version: str) -> GovernedRule:
        try:
            return self._items[(rule_id, version)]
        except KeyError as exc:
            raise KeyError(f"unknown governed rule {rule_id}@{version}") from exc

    def _transition(self, item: GovernedRule, allowed: set[RuleState], target: RuleState) -> None:
        if item.state not in allowed:
            raise ValueError(f"cannot transition {item.state.value} to {target.value}")
        item.state = target
