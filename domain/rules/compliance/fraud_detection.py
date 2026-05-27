"""Fraud/waste/abuse indicator rule."""
from __future__ import annotations

from typing import Any

from domain.fraud import FraudScorer
from ..base import Decision, Rule, RuleCategory, RuleResult
from ..utils import get_value


class FraudIndicatorRule(Rule):
    """Flag fraud, waste and abuse patterns using the Phase 4 fraud scorer.

    Source: CMS Program Integrity Manual, HHS-OIG Work Plan, NAIC SIU model practices,
    and FinCEN suspicious activity typologies.
    """

    rule_id = "COMP-FWA-001"
    category = RuleCategory.FRAUD
    priority = 12

    def __init__(self, scorer: FraudScorer | None = None, review_threshold: float = 0.10) -> None:
        self.scorer = scorer or FraudScorer()
        self.review_threshold = review_threshold

    def evaluate(self, claim: Any) -> RuleResult:
        score = self.scorer.score(claim, get_value(claim, 'history', []) or [])
        if score.score >= self.review_threshold:
            return RuleResult(Decision.NEEDS_REVIEW, score.explanation, self.rule_id, self.category, {'indicators': score.indicators, 'fraud_score': score.score})
        return RuleResult(Decision.ALLOW, score.explanation, self.rule_id, self.category, {'indicators': score.indicators, 'fraud_score': score.score})
