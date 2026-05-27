"""Embedding generation with Azure OpenAI and deterministic fallback."""
from __future__ import annotations

import os
from typing import Iterable, List

from mcp.llm.azure_openai import AzureOpenAIProvider
from mcp.llm.mock import MockLLMProvider


class EmbeddingGenerator:
    def __init__(self, model: str = "text-embedding-3-small", dimensions: int = 256) -> None:
        self.model = model
        self.dimensions = dimensions
        self.use_fallback = not bool(os.getenv("AZURE_OPENAI_KEY") and os.getenv("AZURE_OPENAI_ENDPOINT"))
        self.provider = MockLLMProvider() if self.use_fallback else AzureOpenAIProvider()

    async def embed(self, texts: Iterable[str]) -> List[List[float]]:
        return await self.provider.embed_texts(list(texts), dimensions=self.dimensions, deployment=self.model)

    @property
    def model_name(self) -> str:
        return "hash-fallback" if self.use_fallback else self.model
