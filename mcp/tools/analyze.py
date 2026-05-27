"""analyze tool: run domain rules against a claim."""
from __future__ import annotations

from typing import Any, Dict, List

from domain.rules.engine import RulesEngine
from domain.rules.medical.bundling import NCCIBundlingRule
from domain.rules.medical.coverage import InNetworkCoverageRule
from domain.rules.medical.duplicate_billing import DuplicateBillingRule
from domain.rules.medical.medical_necessity import MedicalNecessityRule
from mcp.registry import Tool
from mcp.rag.retriever import RAGRetriever
from mcp.tools._domain_data import synthesize_claim

INPUT_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "claim_id": {"type": "string", "description": "Unique claim ID"},
        "domain": {"type": "string", "enum": ["medical_professional", "medical_institutional", "dental", "pharmacy", "vision_medical", "vision_benefit", "reimbursement", "life", "property", "auto"]},
        "include_rag_context": {"type": "boolean", "default": True},
    },
    "required": ["claim_id", "domain"],
    "additionalProperties": False,
}

OUTPUT_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "claim_id": {"type": "string"}, "decision": {"type": "string"}, "confidence": {"type": "number"}, "reasoning": {"type": "string"}, "rag_sources": {"type": "array", "items": {"type": "string"}}, "rule_citations": {"type": "array", "items": {"type": "object"}},
    },
    "required": ["claim_id", "decision", "confidence"],
}


def _engine() -> RulesEngine:
    return (RulesEngine()
            .register_rule(InNetworkCoverageRule())
            .register_rule(DuplicateBillingRule())
            .register_rule(NCCIBundlingRule())
            .register_rule(MedicalNecessityRule()))


def _citations(results: List[Any]) -> List[Dict[str, Any]]:
    return [{"rule_id": r.rule_id, "category": str(r.category.value), "decision": str(r.decision.value), "reason": r.reason, "metadata": r.metadata} for r in results]


async def _invoke(args: Dict[str, Any]) -> Dict[str, Any]:
    claim = synthesize_claim(args)
    execution = _engine().evaluate(claim)
    citations = _citations(execution.results)
    confidence = 0.94 if execution.overall.value == "allow" else 0.88
    reasoning = "; ".join(c["reason"] for c in citations) or "No applicable rules fired."
    rag_sources = [f"rule://{c['rule_id']}" for c in citations]
    if args.get("include_rag_context", True):
        try:
            rag_hits = await RAGRetriever().search(f"{args['domain']} {args['claim_id']} {reasoning}", k=2)
            rag_sources.extend(hit.id for hit in rag_hits)
        except Exception:
            pass
    return {
        "claim_id": args["claim_id"],
        "domain": args["domain"],
        "decision": execution.overall.value,
        "confidence": confidence,
        "reasoning": reasoning,
        "rag_sources": rag_sources if args.get("include_rag_context", True) else [],
        "rule_citations": citations,
    }

tool = Tool("analyze", "Analyze a claim with the domain RulesEngine and return a decision with rule citations.", INPUT_SCHEMA, OUTPUT_SCHEMA, _invoke, agent_only=False)
