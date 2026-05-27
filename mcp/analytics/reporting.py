"""Daily and weekly aggregate report generation."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Dict

from .conversation_metrics import ConversationMetricsStore, get_conversation_store


class AnalyticsReporter:
    def __init__(self, store: ConversationMetricsStore | None = None) -> None:
        self.store = store or get_conversation_store()

    def daily(self, day: datetime | None = None) -> Dict[str, Any]:
        day = day or datetime.now(timezone.utc)
        start = day.replace(hour=0, minute=0, second=0, microsecond=0)
        end = start + timedelta(days=1)
        return {"period": "daily", "from": start.isoformat(), "to": end.isoformat(), "summary": self.store.summary(start.isoformat(), end.isoformat())}

    def weekly(self, end_day: datetime | None = None) -> Dict[str, Any]:
        end = end_day or datetime.now(timezone.utc)
        start = end - timedelta(days=7)
        return {"period": "weekly", "from": start.isoformat(), "to": end.isoformat(), "summary": self.store.summary(start.isoformat(), end.isoformat())}
