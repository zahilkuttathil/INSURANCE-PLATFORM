"""LLM provider factory."""
from __future__ import annotations

import os

from mcp.llm.azure_openai import AzureOpenAIProvider
from mcp.llm.mock import MockLLMProvider
from mcp.llm.provider import LLMProvider


def get_llm_provider() -> LLMProvider:
    provider = os.getenv("LLM_PROVIDER", "mock").lower()
    if provider == "azure_openai":
        return AzureOpenAIProvider()
    return MockLLMProvider()
