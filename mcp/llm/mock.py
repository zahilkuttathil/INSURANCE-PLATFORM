"""Deterministic local LLM provider for tests and offline demos."""
from __future__ import annotations

import hashlib
import math
import re
from typing import Any, Dict, Iterable, List, Sequence

from mcp.llm.provider import LLMProvider

TOKEN_RE = re.compile(r"[a-z0-9]+", re.I)


def deterministic_embedding(text: str, dimensions: int = 256) -> List[float]:
    vector = [0.0] * dimensions
    tokens = TOKEN_RE.findall(text.lower()) or [text.lower()]
    for token in tokens:
        digest = hashlib.sha256(token.encode("utf-8")).digest()
        idx = int.from_bytes(digest[:4], "big") % dimensions
        sign = 1.0 if digest[4] % 2 == 0 else -1.0
        vector[idx] += sign * (1.0 + (digest[5] / 255.0))
    norm = math.sqrt(sum(v * v for v in vector)) or 1.0
    return [v / norm for v in vector]


class MockLLMProvider(LLMProvider):
    name = "mock"

    def __init__(self, model_name: str | None = None) -> None:
        self.model_name = model_name or self.name

    async def chat_completion(self, messages: Sequence[Dict[str, str]], **kwargs: Any) -> Dict[str, Any]:
        prompt = "\n".join(m.get("content", "") for m in messages)
        model = kwargs.get("model") or self.model_name
        snippets = []
        for line in prompt.splitlines():
            if line.strip().startswith("[") or "Context" in line:
                snippets.append(line.strip())
        prefix = "Mock answer" if model in {"mock", self.name} else f"Mock {model} answer"
        content = f"{prefix}: " + (" ".join(snippets[:3]) if snippets else prompt[-240:])
        return {"content": content[:1200], "tokens_in": len(prompt.split()), "tokens_out": len(content.split()), "provider": self.name, "model": model}

    async def embed_texts(self, texts: Iterable[str], **kwargs: Any) -> List[List[float]]:
        dimensions = int(kwargs.get("dimensions", 256))
        return [deterministic_embedding(text, dimensions) for text in texts]
