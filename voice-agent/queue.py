"""Per-agent priority queue for inbound voice sessions."""
from __future__ import annotations

import heapq
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from itertools import count
from typing import Any, Dict, List

_PRIORITY = {"urgent_claim": 0, "emergency": 0, "high": 1, "normal": 5, "low": 9}
_COUNTER = count()


@dataclass(order=True)
class VoiceQueueItem:
    sort_key: tuple[int, int] = field(init=False, repr=False)
    agent_id: str
    session_id: str
    payload: Dict[str, Any] = field(default_factory=dict)
    priority: str = "normal"
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def __post_init__(self) -> None:
        claim_type = str(self.payload.get("claim_type", "")).lower()
        priority = "urgent_claim" if claim_type in {"urgent", "emergency", "fatality"} else self.priority
        self.priority = priority
        self.sort_key = (_PRIORITY.get(priority, 5), next(_COUNTER))


class VoicePriorityQueue:
    def __init__(self) -> None:
        self._queues: Dict[str, List[VoiceQueueItem]] = {}

    def enqueue(self, agent_id: str, session_id: str, payload: Dict[str, Any] | None = None, priority: str = "normal") -> VoiceQueueItem:
        item = VoiceQueueItem(agent_id=agent_id, session_id=session_id, payload=payload or {}, priority=priority)
        heapq.heappush(self._queues.setdefault(agent_id, []), item)
        return item

    def dequeue(self, agent_id: str) -> VoiceQueueItem | None:
        queue = self._queues.get(agent_id, [])
        return heapq.heappop(queue) if queue else None

    def snapshot(self, agent_id: str) -> List[Dict[str, Any]]:
        return [asdict(item) for item in sorted(self._queues.get(agent_id, []))]
