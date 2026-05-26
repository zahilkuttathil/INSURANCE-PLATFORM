"""projection tool: ACA Sandbox actuarial projection."""

from __future__ import annotations

from typing import Any, Dict

from mcp.registry import Tool

INPUT_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "projection_type": {
            "type": "string",
            "enum": ["severity", "ibnr", "stress_test"],
        },
        "claim_id": {"type": "string"},
        "claim_type": {"type": "string"},
        "scenarios": {
            "type": "array",
            "items": {"type": "object"},
        },
    },
    "required": ["projection_type"],
    "additionalProperties": False,
}

OUTPUT_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "projection_type": {"type": "string"},
        "expected_value": {"type": "number"},
        "confidence_interval": {
            "type": "object",
            "properties": {"low": {"type": "number"}, "high": {"type": "number"}},
        },
        "scenarios": {"type": "array"},
    },
    "required": ["projection_type", "expected_value"],
}


async def _invoke(args: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "projection_type": args["projection_type"],
        "claim_id": args.get("claim_id"),
        "expected_value": 12500.0,
        "confidence_interval": {"low": 9800.0, "high": 16200.0},
        "scenarios": args.get("scenarios", []),
        "note": "Stubbed projection - ACA Sandbox integration pending.",
    }


tool = Tool(
    name="projection",
    description="[AGENT-ONLY] Run ACA Sandbox projection for severity, IBNR, or stress testing.",
    input_schema=INPUT_SCHEMA,
    output_schema=OUTPUT_SCHEMA,
    invoker=_invoke,
    agent_only=True,
)
