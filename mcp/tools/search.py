"""search tool: TF-IDF-ish keyword search over reference catalogs/fixtures."""
from __future__ import annotations

from collections import Counter
from typing import Any, Dict, List

from mcp.registry import Tool
from mcp.tools._domain_data import reference_documents, tokenize

INPUT_SCHEMA: Dict[str, Any] = {"type": "object", "properties": {"query": {"type": "string", "minLength": 1}, "persona": {"type": "string"}, "top_k": {"type": "integer", "minimum": 1, "maximum": 50, "default": 5}}, "required": ["query"], "additionalProperties": False}
OUTPUT_SCHEMA: Dict[str, Any] = {"type": "object", "properties": {"query": {"type": "string"}, "results": {"type": "array", "items": {"type": "object", "properties": {"id": {"type": "string"}, "score": {"type": "number"}, "snippet": {"type": "string"}}}}}, "required": ["query", "results"]}


def _snippet(text: str, terms: List[str]) -> str:
    lower = text.lower()
    idxs = [lower.find(t) for t in terms if lower.find(t) >= 0]
    start = max(0, min(idxs) - 60) if idxs else 0
    return text[start:start + 220].replace("\n", " ")


async def _invoke(args: Dict[str, Any]) -> Dict[str, Any]:
    terms = tokenize(args["query"])
    docs = reference_documents()
    doc_tokens = [(doc, tokenize(doc.get("title", "") + " " + doc.get("text", ""))) for doc in docs]
    df = Counter(term for term in set(terms) for _, toks in doc_tokens if term in set(toks))
    scored = []
    for doc, toks in doc_tokens:
        counts = Counter(toks)
        score = 0.0
        for term in terms:
            if counts[term]:
                idf = 1.0 + (len(docs) / max(1, df[term]))
                score += counts[term] * idf
        if args.get("persona") and args["persona"].lower() in doc.get("text", "").lower():
            score += 0.5
        if score > 0:
            scored.append((score / max(1, len(toks) ** 0.5), doc))
    scored.sort(key=lambda item: item[0], reverse=True)
    results = [{"id": str(doc.get("id")), "title": doc.get("title", ""), "score": round(score, 4), "snippet": _snippet(doc.get("text", ""), terms), "source": doc.get("source")} for score, doc in scored[:args.get("top_k", 5)]]
    return {"query": args["query"], "persona": args.get("persona"), "results": results}

tool = Tool("search", "Keyword-ranked search over policy/glossary reference catalogs and fixture documents.", INPUT_SCHEMA, OUTPUT_SCHEMA, _invoke, agent_only=False)
