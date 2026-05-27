"""Per-conversation analytics with mocked sentiment classification."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from statistics import mean
from typing import Any, Dict, List


@dataclass
class ConversationMetrics:
    conversation_id: str
    turns: int = 0
    total_latency_ms: float = 0.0
    resolution_flag: bool = False
    user_sentiment: str = "neutral"
    escalation_flag: bool = False
    started_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    @property
    def average_latency_ms(self) -> float:
        return round(self.total_latency_ms / self.turns, 3) if self.turns else 0.0

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self) | {"average_latency_ms": self.average_latency_ms}


class ConversationMetricsStore:
    def __init__(self) -> None:
        self._items: Dict[str, ConversationMetrics] = {}

    def record_turn(self, conversation_id: str, latency_ms: float, user_text: str = "", resolved: bool = False, escalated: bool = False) -> ConversationMetrics:
        metric = self._items.setdefault(conversation_id, ConversationMetrics(conversation_id))
        metric.turns += 1
        metric.total_latency_ms += latency_ms
        metric.resolution_flag = metric.resolution_flag or resolved
        metric.escalation_flag = metric.escalation_flag or escalated
        metric.user_sentiment = classify_sentiment(user_text)
        metric.updated_at = datetime.now(timezone.utc).isoformat()
        return metric

    def list(self, from_ts: str | None = None, to_ts: str | None = None) -> List[Dict[str, Any]]:
        return [item.to_dict() for item in self._items.values() if _within(item.started_at, from_ts, to_ts)]

    def summary(self, from_ts: str | None = None, to_ts: str | None = None) -> Dict[str, Any]:
        rows = self.list(from_ts, to_ts)
        return {
            "conversations": len(rows),
            "turns": sum(row["turns"] for row in rows),
            "resolution_rate": round(sum(1 for row in rows if row["resolution_flag"]) / len(rows), 4) if rows else 0.0,
            "escalations": sum(1 for row in rows if row["escalation_flag"]),
            "average_latency_ms": round(mean(row["average_latency_ms"] for row in rows), 3) if rows else 0.0,
            "sentiment": {label: sum(1 for row in rows if row["user_sentiment"] == label) for label in ["positive", "neutral", "negative"]},
        }


def classify_sentiment(text: str) -> str:
    lowered = text.lower()
    if any(word in lowered for word in ["thanks", "great", "helpful", "resolved"]):
        return "positive"
    if any(word in lowered for word in ["angry", "bad", "frustrated", "unhappy", "complaint"]):
        return "negative"
    return "neutral"


def _within(ts: str, from_ts: str | None, to_ts: str | None) -> bool:
    return (not from_ts or ts >= from_ts) and (not to_ts or ts <= to_ts)


_DEFAULT_STORE = ConversationMetricsStore()


def get_conversation_store() -> ConversationMetricsStore:
    return _DEFAULT_STORE
