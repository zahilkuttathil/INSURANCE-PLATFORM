"""explain tool: natural-language claim decision explanation."""
from __future__ import annotations

from typing import Any, Dict

from mcp.registry import Tool
from mcp.tools import analyze

INPUT_SCHEMA: Dict[str, Any] = {"type": "object", "properties": {"claim_id": {"type": "string"}, "decision": {"type": "string"}, "domain": {"type": "string", "default": "medical_professional"}, "rule_citations": {"type": "array", "items": {"type": "object"}}}, "required": ["claim_id", "decision"], "additionalProperties": False}
OUTPUT_SCHEMA: Dict[str, Any] = {"type": "object", "properties": {"claim_id": {"type": "string"}, "explanation": {"type": "string"}, "citations": {"type": "array"}}, "required": ["claim_id", "explanation", "citations"]}


async def _invoke(args: Dict[str, Any]) -> Dict[str, Any]:
    citations = args.get("rule_citations")
    if citations is None:
        analyzed = await analyze.tool.invoke({"claim_id": args["claim_id"], "domain": args.get("domain", "medical_professional")})
        citations = analyzed.get("rule_citations", [])
    decision = args["decision"].replace("_", " ")
    if not citations:
        explanation = f"Claim {args['claim_id']} is {decision}. No automated rule citations were available, so a human reviewer should verify the outcome."
    else:
        reasons = "; ".join(f"{c.get('rule_id')}: {c.get('reason')}" for c in citations)
        explanation = f"Claim {args['claim_id']} is {decision} based on the configured rules. The key findings were: {reasons}. This is generated prose; the cited rule outcomes remain the source of truth."
    return {"claim_id": args["claim_id"], "explanation": explanation, "citations": citations}

tool = Tool("explain", "[AGENT-ONLY] Generate a plain-language explanation for a claim decision with rule citations.", INPUT_SCHEMA, OUTPUT_SCHEMA, _invoke, agent_only=True)
