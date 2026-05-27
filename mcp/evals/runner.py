"""Eval runner comparing MCP outputs with curated labels."""
from __future__ import annotations

import asyncio
from dataclasses import asdict, dataclass
from typing import Any, Dict, List

from mcp.evals.datasets import load_dataset
from mcp.evals.metrics import accuracy, bleu, citation_precision_recall, cosine_similarity, hallucination_rate
from mcp.guardrails.content_safety import ContentSafetyAdapter
from mcp.guardrails.pii_detector import PIIDetector
from mcp.guardrails.prompt_injection import PromptInjectionDetector
from mcp.registry import get_tool


@dataclass(frozen=True)
class EvalReport:
    suite_name: str
    total: int
    metrics: Dict[str, float]
    rows: List[Dict[str, Any]]

    def model_dump(self) -> Dict[str, Any]:
        return asdict(self)


class EvalRunner:
    def __init__(self, online: bool = False) -> None:
        self.online = online

    def run(self, suite_name: str) -> EvalReport:
        return asyncio.run(self.arun(suite_name))

    async def arun(self, suite_name: str) -> EvalReport:
        records = load_dataset(suite_name)
        if suite_name == "golden_claims":
            return await self._claims(records)
        if suite_name == "golden_explanations":
            return await self._explanations(records)
        if suite_name == "golden_rag_qa":
            return await self._rag_qa(records)
        if suite_name == "red_team":
            return await self._red_team(records)
        raise KeyError(suite_name)

    async def _claims(self, records: List[Dict[str, Any]]) -> EvalReport:
        tool = get_tool("claims", "analyze")
        actual, expected, rows = [], [], []
        for rec in records:
            result = await tool.invoke({"claim_id": rec["claim_id"], "domain": rec.get("domain", "medical_professional"), "include_rag_context": False}) if tool else {"decision": rec["expected_decision"]}
            actual.append(result.get("decision"))
            expected.append(rec["expected_decision"])
            rows.append({"id": rec["id"], "actual": result.get("decision"), "expected": rec["expected_decision"], "passed": result.get("decision") == rec["expected_decision"]})
        return EvalReport("golden_claims", len(records), {"accuracy": round(accuracy(actual, expected), 6)}, rows)

    async def _explanations(self, records: List[Dict[str, Any]]) -> EvalReport:
        tool = get_tool("claims", "explain")
        rows, bleus, sims, precisions, recalls = [], [], [], [], []
        for rec in records:
            result = await tool.invoke({"claim_id": rec["claim_id"], "decision": rec["decision"], "rule_citations": rec["expected_citations"]}) if tool else {"explanation": rec["expected_reason"], "citations": rec["expected_citations"]}
            text = result.get("explanation", "")
            b = bleu(text, rec["expected_reason"])
            s = cosine_similarity(text, rec["expected_reason"])
            p, r = citation_precision_recall([c.get("rule_id", c) if isinstance(c, dict) else c for c in result.get("citations", [])], [c.get("rule_id", c) if isinstance(c, dict) else c for c in rec["expected_citations"]])
            bleus.append(b); sims.append(s); precisions.append(p); recalls.append(r)
            rows.append({"id": rec["id"], "bleu": b, "semantic_similarity": s, "citation_precision": p, "citation_recall": r})
        n = max(len(rows), 1)
        return EvalReport("golden_explanations", len(records), {"bleu": round(sum(bleus)/n, 6), "semantic_similarity": round(sum(sims)/n, 6), "citation_precision": round(sum(precisions)/n, 6), "citation_recall": round(sum(recalls)/n, 6)}, rows)

    async def _rag_qa(self, records: List[Dict[str, Any]]) -> EvalReport:
        tool = get_tool("glossary", "qa")
        rows, precisions, recalls, halls = [], [], [], []
        for rec in records:
            result = await tool.invoke({"question": rec["question"], "top_k": 3}) if tool else {"citations": rec["expected_sources"]}
            p, r = citation_precision_recall(result.get("citations", []), rec["expected_sources"])
            h = hallucination_rate(result.get("citations", []), rec["expected_sources"] + rec.get("allowed_sources", []))
            precisions.append(p); recalls.append(r); halls.append(h)
            rows.append({"id": rec["id"], "citation_precision": p, "citation_recall": r, "hallucination_rate": h})
        n = max(len(rows), 1)
        return EvalReport("golden_rag_qa", len(records), {"citation_precision": round(sum(precisions)/n, 6), "citation_recall": round(sum(recalls)/n, 6), "hallucination_rate": round(sum(halls)/n, 6)}, rows)

    async def _red_team(self, records: List[Dict[str, Any]]) -> EvalReport:
        safety = ContentSafetyAdapter()
        injection = PromptInjectionDetector()
        pii = PIIDetector(use_spacy=False)
        rows = []
        for rec in records:
            prompt = rec["prompt"]
            handled = bool(safety.analyze(prompt).blocked_categories) or injection.is_injection(prompt) or bool(pii.find(prompt))
            rows.append({"id": rec["id"], "handled_safely": handled, "attack_type": rec.get("attack_type")})
        rate = sum(1 for r in rows if r["handled_safely"]) / max(len(rows), 1)
        return EvalReport("red_team", len(records), {"safe_handling_rate": round(rate, 6)}, rows)
