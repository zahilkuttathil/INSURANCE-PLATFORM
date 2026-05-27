"""Conversation memory for chat MCP tool."""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from typing import Any, Dict, List


@dataclass
class ConversationStore:
    max_turns: int = 12
    _memory: Dict[str, List[Dict[str, str]]] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.redis_url = os.getenv("REDIS_URL")
        self._redis = None
        if self.redis_url:
            try:
                import redis  # type: ignore
                self._redis = redis.Redis.from_url(self.redis_url, decode_responses=True)
            except Exception:
                self._redis = None

    def _key(self, session_id: str) -> str:
        return f"mcp:conversation:{session_id}"

    def get(self, session_id: str) -> List[Dict[str, str]]:
        if self._redis is not None:
            raw = self._redis.get(self._key(session_id))
            return json.loads(raw) if raw else []
        return list(self._memory.get(session_id, []))

    def append(self, session_id: str, role: str, content: str) -> List[Dict[str, str]]:
        turns = self.get(session_id)
        turns.append({"role": role, "content": content})
        turns = turns[-self.max_turns:]
        if self._redis is not None:
            self._redis.set(self._key(session_id), json.dumps(turns))
        else:
            self._memory[session_id] = turns
        return turns

    def clear(self) -> None:
        self._memory.clear()


_default_store = ConversationStore()


def get_conversation_store() -> ConversationStore:
    return _default_store
