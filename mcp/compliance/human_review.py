"""Threshold based human-in-the-loop routing."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List
from uuid import uuid4


@dataclass
class ReviewItem:
    id: str
    payload: Dict[str, Any]
    reason: str
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class HumanReviewQueue:
    def __init__(self, confidence_threshold: float = 0.7, fraud_threshold: float = 0.6) -> None:
        self.confidence_threshold = confidence_threshold
        self.fraud_threshold = fraud_threshold
        self.items: List[ReviewItem] = []

    def route_if_needed(self, payload: Dict[str, Any], confidence: float, fraud_score: float) -> Dict[str, Any]:
        reasons = []
        if confidence < self.confidence_threshold:
            reasons.append("low_confidence")
        if fraud_score > self.fraud_threshold:
            reasons.append("fraud_risk")
        if not reasons:
            return {"routed": False, "reasons": [], "queue_size": len(self.items)}
        item = ReviewItem(id=f"review-{uuid4().hex[:10]}", payload=payload, reason=",".join(reasons))
        self.items.append(item)
        return {"routed": True, "reasons": reasons, "review_id": item.id, "queue_size": len(self.items)}

    def list(self) -> List[Dict[str, Any]]:
        return [asdict(item) for item in self.items]
