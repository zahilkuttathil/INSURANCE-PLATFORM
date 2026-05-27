"""In-conversation feedback capture for offline training."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Dict, List
from uuid import uuid4


@dataclass
class FeedbackRecord:
    id: str
    conversation_id: str
    answered: bool
    comment: str = ""
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class FeedbackStore:
    def __init__(self) -> None:
        self.records: List[FeedbackRecord] = []

    def prompt(self) -> str:
        return "Did this answer your question?"

    def record(self, conversation_id: str, answered: bool, comment: str = "") -> FeedbackRecord:
        record = FeedbackRecord(f"fb-{uuid4().hex[:10]}", conversation_id, answered, comment)
        self.records.append(record)
        return record

    def export(self) -> List[Dict[str, str | bool]]:
        return [asdict(record) for record in self.records]
