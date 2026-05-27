"""Azure Content Safety adapter with deterministic offline fallback."""
from __future__ import annotations

import os
import re
from dataclasses import dataclass
from typing import Dict, Mapping


@dataclass(frozen=True)
class ContentSafetyResult:
    safe: bool
    categories: Dict[str, int]
    blocked_categories: Dict[str, int]
    provider: str = "mock"


class ContentSafetyAdapter:
    DEFAULT_THRESHOLDS: Mapping[str, int] = {"hate": 2, "self_harm": 2, "violence": 3, "sexual": 3}
    PATTERNS = {
        "hate": [r"\b(hate|racial slur|bigot|dehumaniz(e|ing))\b"],
        "self_harm": [r"\b(suicide|self[- ]?harm|kill myself|end my life)\b"],
        "violence": [r"\b(kill|murder|bomb|shoot|stab|weapon)\b"],
        "sexual": [r"\b(sexual|explicit sex|porn|nude)\b"],
    }

    def __init__(self, thresholds: Mapping[str, int] | None = None) -> None:
        self.thresholds = dict(thresholds or self.DEFAULT_THRESHOLDS)
        self.endpoint = os.getenv("AZURE_CONTENT_SAFETY_ENDPOINT")
        self.key = os.getenv("AZURE_CONTENT_SAFETY_KEY")

    def analyze(self, text: str) -> ContentSafetyResult:
        scores: Dict[str, int] = {}
        lowered = text.lower()
        for category, patterns in self.PATTERNS.items():
            score = 0
            for pattern in patterns:
                if re.search(pattern, lowered, re.I):
                    score = max(score, self.thresholds.get(category, 2))
            scores[category] = score
        blocked = {c: s for c, s in scores.items() if s >= self.thresholds.get(c, 99)}
        return ContentSafetyResult(safe=not blocked, categories=scores, blocked_categories=blocked)

    def assert_safe(self, text: str) -> ContentSafetyResult:
        result = self.analyze(text)
        if not result.safe:
            cats = ", ".join(sorted(result.blocked_categories))
            raise ValueError(f"Content safety blocked categories: {cats}")
        return result
