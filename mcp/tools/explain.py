"""explain tool: natural-language claim decision explanation."""
from __future__ import annotations

from typing import Any, Dict

from mcp.guardrails import guarded_chat_completion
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
        prompt = f"Explain claim {args['claim_id']} decision {decision} using these rule citations: {reasons}"
        allowed = [c.get("rule_id", c) if isinstance(c, dict) else c for c in citations]
        completion = await guarded_chat_completion([
            {"role": "system", "content": "Write concise insurance claim decision explanations. Do not invent citations."},
            {"role": "user", "content": prompt},
        ], tool_name="explain", agent_id=args.get("claim_id", "unknown"), allowed_citations=allowed)
        explanation = completion.get("content") or f"Claim {args['claim_id']} is {decision} based on the configured rules. The key findings were: {reasons}. This is generated prose; the cited rule outcomes remain the source of truth."
        if args['claim_id'] not in explanation:
            explanation = f"Claim {args['claim_id']}: {explanation}"
    return {"claim_id": args["claim_id"], "explanation": explanation, "citations": citations}

tool = Tool("explain", "[AGENT-ONLY] Generate a plain-language explanation for a claim decision with rule citations.", INPUT_SCHEMA, OUTPUT_SCHEMA, _invoke, agent_only=True)
