"""Q&A over indexed glossary/policy documents."""
from __future__ import annotations

from typing import Any, Dict

from mcp.guardrails import guarded_chat_completion
from mcp.rag.retriever import RAGRetriever
from mcp.registry import Tool

INPUT_SCHEMA: Dict[str, Any] = {"type": "object", "properties": {"question": {"type": "string", "minLength": 1}, "top_k": {"type": "integer", "minimum": 1, "maximum": 10, "default": 3}}, "required": ["question"], "additionalProperties": False}
OUTPUT_SCHEMA: Dict[str, Any] = {"type": "object", "properties": {"answer": {"type": "string"}, "citations": {"type": "array", "items": {"type": "string"}}, "results": {"type": "array"}}, "required": ["answer", "citations"]}


async def _invoke(args: Dict[str, Any]) -> Dict[str, Any]:
    question = args["question"]
    results = await RAGRetriever().search(question, k=args.get("top_k", 3))
    context = "\n".join(f"[{r.id}] {r.snippet}" for r in results)
    citations = list(dict.fromkeys(r.id for r in results))
    completion = await guarded_chat_completion([
        {"role": "system", "content": "Answer insurance policy and glossary questions using only cited context."},
        {"role": "user", "content": f"Question: {question}\nContext:\n{context}"},
    ], tool_name="qa", agent_id=args.get("agent_id", "unknown"), allowed_citations=citations)
    answer = completion.get("content", "") or (results[0].snippet if results else "No indexed policy context was found.")
    return {"answer": answer, "citations": citations, "results": [r.__dict__ for r in results]}


tool = Tool("qa", "[AGENT-ONLY] Answer questions over indexed policy/glossary documents with citations.", INPUT_SCHEMA, OUTPUT_SCHEMA, _invoke, agent_only=True)
