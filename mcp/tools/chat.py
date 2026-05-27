"""Multi-turn RAG-augmented chat over claims context."""
from __future__ import annotations

from typing import Any, Dict, List

from mcp.guardrails import guarded_chat_completion
from mcp.memory.conversation_store import get_conversation_store
from mcp.rag.retriever import RAGRetriever
from mcp.registry import Tool

INPUT_SCHEMA: Dict[str, Any] = {"type": "object", "properties": {"session_id": {"type": "string", "minLength": 1}, "message": {"type": "string", "minLength": 1}, "context": {"type": "object"}}, "required": ["session_id", "message"], "additionalProperties": False}
OUTPUT_SCHEMA: Dict[str, Any] = {"type": "object", "properties": {"session_id": {"type": "string"}, "answer": {"type": "string"}, "citations": {"type": "array"}, "memory_turns": {"type": "integer"}}, "required": ["session_id", "answer", "citations", "memory_turns"]}


def _messages(history: List[Dict[str, str]], message: str, context_block: str) -> List[Dict[str, str]]:
    return [
        {"role": "system", "content": "You are an insurance claims copilot. Use conversation memory and retrieved context; cite document IDs."},
        *history,
        {"role": "user", "content": f"Retrieved context:\n{context_block}\n\nUser message: {message}"},
    ]


async def _invoke(args: Dict[str, Any]) -> Dict[str, Any]:
    session_id = args["session_id"]
    message = args["message"]
    store = get_conversation_store()
    history = store.get(session_id)
    results = await RAGRetriever().search(message, k=3)
    context_block = "\n".join(f"[{r.id}] {r.snippet}" for r in results)
    if args.get("context"):
        context_block += f"\nExplicit context: {args['context']}"
    citations = [r.id for r in results]
    completion = await guarded_chat_completion(_messages(history, message, context_block), tool_name="chat", agent_id=session_id, allowed_citations=citations)
    answer = completion.get("content", "")
    if not answer:
        answer = f"I found {len(results)} relevant policy snippets for this claim question."
    store.append(session_id, "user", message)
    turns = store.append(session_id, "assistant", answer)
    return {"session_id": session_id, "answer": answer, "citations": citations, "memory_turns": len(turns), "retrieved_snippets": [r.snippet for r in results]}


tool = Tool("chat", "[AGENT-ONLY] Multi-turn claims chat with short-term memory and RAG context.", INPUT_SCHEMA, OUTPUT_SCHEMA, _invoke, agent_only=True)
