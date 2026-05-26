"""search tool: RAG search over policies/glossary."""

from __future__ import annotations

from typing import Any, Dict

from mcp.registry import Tool

INPUT_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "query": {"type": "string", "minLength": 1},
        "persona": {"type": "string"},
        "top_k": {"type": "integer", "minimum": 1, "maximum": 50, "default": 5},
    },
    "required": ["query"],
    "additionalProperties": False,
}

OUTPUT_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "query": {"type": "string"},
        "results": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "score": {"type": "number"},
                    "snippet": {"type": "string"},
                },
            },
        },
    },
    "required": ["query", "results"],
}


async def _invoke(args: Dict[str, Any]) -> Dict[str, Any]:
    top_k = args.get("top_k", 5)
    return {
        "query": args["query"],
        "persona": args.get("persona"),
        "results": [
            {
                "id": f"doc-{i}",
                "score": round(0.9 - i * 0.1, 2),
                "snippet": f"Stub result {i} for '{args['query']}'.",
            }
            for i in range(min(top_k, 3))
        ],
    }


tool = Tool(
    name="search",
    description="Vector/RAG search over policy and glossary indexes.",
    input_schema=INPUT_SCHEMA,
    output_schema=OUTPUT_SCHEMA,
    invoker=_invoke,
    agent_only=False,
)
