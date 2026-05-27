"""Azure OpenAI provider with graceful fallback when SDK/config is absent."""
from __future__ import annotations

import asyncio
import os
from typing import Any, Dict, Iterable, List, Sequence

from mcp.llm.mock import MockLLMProvider
from mcp.llm.provider import LLMProvider


class AzureOpenAIProvider(LLMProvider):
    name = "azure_openai"

    def __init__(self) -> None:
        self.endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
        self.key = os.getenv("AZURE_OPENAI_KEY")
        self.api_version = os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-15-preview")
        self.chat_deployment = os.getenv("AZURE_OPENAI_CHAT_DEPLOYMENT", "gpt-4o-mini")
        self.embedding_deployment = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "text-embedding-3-small")
        self._mock = MockLLMProvider()

    @property
    def configured(self) -> bool:
        return bool(self.endpoint and self.key)

    def _client(self) -> Any:
        from openai import AzureOpenAI  # type: ignore
        return AzureOpenAI(azure_endpoint=self.endpoint, api_key=self.key, api_version=self.api_version)

    async def chat_completion(self, messages: Sequence[Dict[str, str]], **kwargs: Any) -> Dict[str, Any]:
        if not self.configured:
            return await self._mock.chat_completion(messages, **kwargs)
        try:
            client = self._client()
            response = await asyncio.to_thread(
                lambda: client.chat.completions.create(
                    model=kwargs.get("deployment", self.chat_deployment),
                    messages=list(messages),
                    temperature=float(kwargs.get("temperature", 0.1)),
                )
            )
            content = response.choices[0].message.content or ""
            usage = getattr(response, "usage", None)
            return {
                "content": content,
                "tokens_in": getattr(usage, "prompt_tokens", 0) if usage else 0,
                "tokens_out": getattr(usage, "completion_tokens", 0) if usage else 0,
                "provider": self.name,
            }
        except Exception:
            return await self._mock.chat_completion(messages, **kwargs)

    async def embed_texts(self, texts: Iterable[str], **kwargs: Any) -> List[List[float]]:
        text_list = list(texts)
        if not self.configured:
            return await self._mock.embed_texts(text_list, **kwargs)
        try:
            client = self._client()
            response = await asyncio.to_thread(
                lambda: client.embeddings.create(input=text_list, model=kwargs.get("deployment", self.embedding_deployment))
            )
            return [list(item.embedding) for item in response.data]
        except Exception:
            return await self._mock.embed_texts(text_list, **kwargs)
