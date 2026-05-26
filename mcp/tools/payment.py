"""payment tool: initiate payment for an approved claim (agent-only)."""

from __future__ import annotations

from typing import Any, Dict

from mcp.registry import Tool

INPUT_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "claim_id": {"type": "string"},
        "amount": {"type": "number", "minimum": 0},
        "reason": {"type": "string"},
    },
    "required": ["claim_id", "amount"],
    "additionalProperties": False,
}

OUTPUT_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "payment_id": {"type": "string"},
        "claim_id": {"type": "string"},
        "amount": {"type": "number"},
        "status": {"type": "string"},
    },
    "required": ["payment_id", "claim_id", "amount", "status"],
}


async def _invoke(args: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "payment_id": f"PAY-{args['claim_id']}",
        "claim_id": args["claim_id"],
        "amount": args["amount"],
        "status": "initiated",
        "reason": args.get("reason", ""),
    }


tool = Tool(
    name="payment",
    description="[AGENT-ONLY] Initiate payment processing for an approved claim.",
    input_schema=INPUT_SCHEMA,
    output_schema=OUTPUT_SCHEMA,
    invoker=_invoke,
    agent_only=True,
)
