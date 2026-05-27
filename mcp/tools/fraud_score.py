"""fraud_score tool: score claim fraud indicators."""
from __future__ import annotations

from typing import Any, Dict, List

from mcp.registry import Tool
from mcp.tools._domain_data import find_fixture, synthesize_claim

INPUT_SCHEMA: Dict[str, Any] = {"type": "object", "properties": {"claim_id": {"type": "string"}, "domain": {"type": "string", "default": "medical_professional"}, "amount": {"type": "number"}}, "required": ["claim_id"], "additionalProperties": False}
OUTPUT_SCHEMA: Dict[str, Any] = {"type": "object", "properties": {"claim_id": {"type": "string"}, "score": {"type": "number"}, "indicators": {"type": "array", "items": {"type": "string"}}, "rule_id": {"type": "string"}}, "required": ["claim_id", "score", "indicators"]}


def _fallback_score(claim: Any) -> Dict[str, Any]:
    indicators: List[str] = []
    total = float(getattr(getattr(claim, "total_billed", None), "amount", 0) or 0)
    lines = getattr(claim, "service_lines", []) or []
    if total >= 5000:
        indicators.append("high_billed_amount")
    seen = set()
    for line in lines:
        key = (getattr(line, "cpt_hcpcs_code", None) or getattr(line, "cdt_code", None) or getattr(line, "revenue_code", None), str(getattr(line, "service_date", "")))
        if key in seen:
            indicators.append("duplicate_code_same_date")
            break
        seen.add(key)
    provider = getattr(claim, "billing_provider", None) or getattr(claim, "billing_dentist", None) or getattr(claim, "billing_facility", None)
    if provider is not None and getattr(provider, "in_network", True) is False:
        indicators.append("out_of_network_provider")
    score = min(1.0, 0.15 + 0.25 * len(set(indicators))) if indicators else 0.05
    return {"score": round(score, 2), "indicators": sorted(set(indicators)), "rule_id": "MCP-FRAUD-FALLBACK"}


async def _invoke(args: Dict[str, Any]) -> Dict[str, Any]:
    claim = synthesize_claim(args)
    try:
        from domain.rules.compliance.fraud_detection import FraudIndicatorRule  # type: ignore
        rule = FraudIndicatorRule()
        result = rule.evaluate(claim)
        indicators = result.metadata.get("indicators", [])
        score = float(result.metadata.get("score", min(1.0, 0.2 * len(indicators))))
        payload = {"score": round(score, 2), "indicators": indicators, "rule_id": result.rule_id, "reason": result.reason}
    except Exception:
        payload = _fallback_score(claim)
    return {"claim_id": args["claim_id"], **payload, "source": (find_fixture(args.get("claim_id"), args.get("domain")) or {}).get("source_file")}

tool = Tool("fraud_score", "[AGENT-ONLY] Score claim fraud indicators using domain FraudIndicatorRule when available.", INPUT_SCHEMA, OUTPUT_SCHEMA, _invoke, agent_only=True)
