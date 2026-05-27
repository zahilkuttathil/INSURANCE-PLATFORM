"""Rules engine - base abstractions."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import date
from enum import Enum
from typing import Any, Dict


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
    """Abstract base for versioned business rules.

    Subclasses cite their source in docstrings. OSFI B-20, HIPAA and NCCI rules
    are jurisdiction scoped; other rules default to global applicability.
    """

    rule_id: str = "rule"
    category: RuleCategory = RuleCategory.COMPLIANCE
    priority: int = 100
    hard_deny: bool = False
    jurisdictions: set[str] = {"*"}
    version: str = "1.0"
    effective_from: date = date(1900, 1, 1)
    effective_until: date | None = None
    deprecated: bool = False
    explanation_template_id: str = "generic"

    def applies_to(self, claim: Any) -> bool:  # pragma: no cover - default trivial
        return True

    def is_effective(self, evaluation_date: date) -> bool:
        return self.effective_from <= evaluation_date and (
            self.effective_until is None or evaluation_date <= self.effective_until
        )

    @abstractmethod
    def evaluate(self, claim: Any) -> RuleResult:
        ...
