"""LLM provider contract used by MCP tools and RAG."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict, Iterable, List, Sequence


class LLMProvider(ABC):
    name = "base"

    @abstractmethod
    async def chat_completion(self, messages: Sequence[Dict[str, str]], **kwargs: Any) -> Dict[str, Any]:
        """Return a chat completion with at least content/tokens keys."""

    @abstractmethod
    async def embed_texts(self, texts: Iterable[str], **kwargs: Any) -> List[List[float]]:
        """Return one embedding per input text."""
