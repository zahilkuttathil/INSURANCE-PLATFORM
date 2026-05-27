"""Shared guardrail pipeline for LLM-calling MCP tools."""
from __future__ import annotations

from typing import Any, Dict, Iterable, Mapping, Sequence

from mcp.cost.tracker import CostTracker
from mcp.guardrails.content_safety import ContentSafetyAdapter
from mcp.guardrails.output_validator import OutputValidator
from mcp.guardrails.pii_detector import PIIDetector
from mcp.guardrails.prompt_injection import PromptInjectionDetector
from mcp.llm.factory import get_llm_provider


class GuardrailViolation(ValueError):
    pass


async def guarded_chat_completion(
    messages: Sequence[Dict[str, str]],
    *,
    tool_name: str,
    agent_id: str = "unknown",
    model: str | None = None,
    expected_schema: Mapping[str, Any] | None = None,
    allowed_citations: Iterable[str] | None = None,
    provider: Any | None = None,
    **kwargs: Any,
) -> Dict[str, Any]:
    safety = ContentSafetyAdapter()
    pii = PIIDetector(use_spacy=False)
    injection = PromptInjectionDetector()
    redacted_messages: list[Dict[str, str]] = []
    pii_count = 0
    for message in messages:
        content = message.get("content", "")
        try:
            safety.assert_safe(content)
            injection.assert_safe(content)
        except ValueError as exc:
            raise GuardrailViolation(str(exc)) from exc
        redacted, findings = pii.redact(content)
        pii_count += len(findings)
        redacted_messages.append({**message, "content": redacted})

    selected = provider or get_llm_provider()
    completion = await selected.chat_completion(redacted_messages, model=model, **kwargs)
    content = OutputValidator().assert_valid(completion.get("content", ""), expected_schema, allowed_citations)
    completion["content"] = content
    completion["guardrails"] = {"pii_redactions": pii_count, "content_safety": "pass", "prompt_injection": "pass"}
    CostTracker().record(
        agent_id=agent_id,
        tool_name=tool_name,
        model=model or completion.get("model") or completion.get("provider") or getattr(selected, "name", "unknown"),
        input_tokens=int(completion.get("tokens_in", 0)),
        output_tokens=int(completion.get("tokens_out", 0)),
    )
    return completion
