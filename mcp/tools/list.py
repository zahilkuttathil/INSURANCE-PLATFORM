"""list tool: paginated listing of resource entities."""

from __future__ import annotations

from typing import Any, Dict

from mcp.registry import Tool

INPUT_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "domain": {"type": "string"},
        "status": {
            "type": "string",
            "enum": ["pending", "approved", "denied", "review"],
        },
        "limit": {"type": "integer", "minimum": 1, "maximum": 200, "default": 50},
        "cursor": {"type": "string"},
    },
    "additionalProperties": False,
}

OUTPUT_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "items": {"type": "array", "items": {"type": "object"}},
        "next_cursor": {"type": ["string", "null"]},
        "total": {"type": "integer"},
    },
    "required": ["items", "total"],
}


async def _invoke(args: Dict[str, Any]) -> Dict[str, Any]:
    limit = args.get("limit", 50)
    items = [
        {
            "id": f"CLM-{1000 + i}",
            "domain": args.get("domain", "medical_professional"),
            "status": args.get("status", "pending"),
            "amount": 1000.0 + i * 25,
        }
        for i in range(min(limit, 5))
    ]
    return {"items": items, "next_cursor": None, "total": len(items)}


tool = Tool(
    name="list",
    description="List resource entities with optional filters (paginated stub).",
    input_schema=INPUT_SCHEMA,
    output_schema=OUTPUT_SCHEMA,
    invoker=_invoke,
    agent_only=False,
)
