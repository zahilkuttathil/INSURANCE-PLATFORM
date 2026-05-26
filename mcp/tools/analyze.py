"""analyze tool: AI analysis of a claim document."""

from __future__ import annotations

from typing import Any, Dict

from mcp.registry import Tool

INPUT_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "claim_id": {"type": "string", "description": "Unique claim ID"},
        "domain": {
            "type": "string",
            "enum": [
                "medical_professional",
                "medical_institutional",
                "dental",
                "pharmacy",
                "vision_medical",
                "vision_benefit",
                "reimbursement",
                "life",
                "property",
                "auto",
            ],
        },
        "include_rag_context": {"type": "boolean", "default": True},
    },
    "required": ["claim_id", "domain"],
    "additionalProperties": False,
}

OUTPUT_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "claim_id": {"type": "string"},
        "decision": {"type": "string"},
        "confidence": {"type": "number"},
        "reasoning": {"type": "string"},
        "rag_sources": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["claim_id", "decision", "confidence"],
}


async def _invoke(args: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "claim_id": args["claim_id"],
        "domain": args["domain"],
        "decision": "review",
        "confidence": 0.72,
        "reasoning": "Stub analysis - backend integration pending.",
        "rag_sources": ["policy://stub/clause-1"] if args.get("include_rag_context", True) else [],
    }


tool = Tool(
    name="analyze",
    description="Analyze a claim document and return AI decision with reasoning.",
    input_schema=INPUT_SCHEMA,
    output_schema=OUTPUT_SCHEMA,
    invoker=_invoke,
    agent_only=False,
)
