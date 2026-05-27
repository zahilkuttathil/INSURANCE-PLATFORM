"""search tool: semantic RAG search over reference catalogs/fixtures."""
from __future__ import annotations

from typing import Any, Dict

from mcp.rag.retriever import RAGRetriever
from mcp.registry import Tool

INPUT_SCHEMA: Dict[str, Any] = {"type": "object", "properties": {"query": {"type": "string", "minLength": 1}, "persona": {"type": "string"}, "top_k": {"type": "integer", "minimum": 1, "maximum": 50, "default": 5}}, "required": ["query"], "additionalProperties": False}
OUTPUT_SCHEMA: Dict[str, Any] = {"type": "object", "properties": {"query": {"type": "string"}, "results": {"type": "array", "items": {"type": "object", "properties": {"id": {"type": "string"}, "score": {"type": "number"}, "snippet": {"type": "string"}, "metadata": {"type": "object"}}}}}, "required": ["query", "results"]}


async def _invoke(args: Dict[str, Any]) -> Dict[str, Any]:
    filters = {"persona": args["persona"]} if args.get("persona") else None
    hits = await RAGRetriever().search(args["query"], k=args.get("top_k", 5), filters=filters)
    if filters and not hits:
        hits = await RAGRetriever().search(args["query"], k=args.get("top_k", 5))
    results = []
    for hit in hits:
        metadata = dict(hit.metadata)
        results.append({
            "id": hit.id,
            "title": metadata.get("title", ""),
            "score": hit.score,
            "snippet": hit.snippet,
            "source": metadata.get("source"),
            "metadata": {
                "source_doc": metadata.get("source_doc", hit.id),
                "chunk_index": metadata.get("chunk_index", 0),
                "embedding_model": metadata.get("embedding_model", "unknown"),
            },
        })
    return {"query": args["query"], "persona": args.get("persona"), "results": results}

tool = Tool("search", "RAG semantic search over policy/glossary reference catalogs and fixture documents.", INPUT_SCHEMA, OUTPUT_SCHEMA, _invoke, agent_only=False)
