"""Rules engine - base abstractions."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, Optional


class RuleCategory(str, Enum):
    COVERAGE = "coverage"
    MEDICAL_NECESSITY = "medical_necessity"
    DUPLICATE_BILLING = "duplicate_billing"
    BUNDLING = "bundling"
    COMPLIANCE = "compliance"
    PAYMENT = "payment"
    FRAUD = "fraud"


class Decision(str, Enum):
    ALLOW = "allow"
    DENY = "deny"
    NEEDS_REVIEW = "needs_review"


@dataclass
class RuleResult:
    decision: Decision
    reason: str
    rule_id: str
    category: RuleCategory
    metadata: Dict[str, Any] = field(default_factory=dict)

    @property
    def is_hard_deny(self) -> bool:
        return self.decision == Decision.DENY


class Rule(ABC):
    """Abstract base for any business rule.

    Subclasses must set `rule_id`, `category`, and implement `evaluate`.
    `priority` controls execution order (lower runs earlier); rules with
    `hard_deny=True` short-circuit the engine when they deny.
    """

    rule_id: str = "rule"
    category: RuleCategory = RuleCategory.COMPLIANCE
    priority: int = 100
    hard_deny: bool = False

    def applies_to(self, claim: Any) -> bool:  # pragma: no cover - default trivial
        return True

    @abstractmethod
    def evaluate(self, claim: Any) -> RuleResult:
        ...
