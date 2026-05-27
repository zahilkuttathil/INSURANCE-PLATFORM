"""RAG retrieval orchestration."""
from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from mcp.rag.embeddings import EmbeddingGenerator
from mcp.rag.indexer import RAGIndexer
from mcp.rag.vector_store import InMemoryFAISS, VectorStore


@dataclass
class RAGResult:
    id: str
    score: float
    snippet: str
    metadata: Dict[str, Any] = field(default_factory=dict)


_DEFAULT_INDEXER: RAGIndexer | None = None
_DEFAULT_LOCK = asyncio.Lock()


async def get_default_indexer() -> RAGIndexer:
    global _DEFAULT_INDEXER
    if _DEFAULT_INDEXER is None or _DEFAULT_INDEXER.store.count() == 0:
        async with _DEFAULT_LOCK:
            if _DEFAULT_INDEXER is None or _DEFAULT_INDEXER.store.count() == 0:
                _DEFAULT_INDEXER = RAGIndexer(store=InMemoryFAISS())
                await _DEFAULT_INDEXER.index_documents()
    return _DEFAULT_INDEXER


def reset_default_indexer() -> None:
    global _DEFAULT_INDEXER
    _DEFAULT_INDEXER = None


class RAGRetriever:
    def __init__(self, store: VectorStore | None = None, embeddings: EmbeddingGenerator | None = None) -> None:
        self.store = store
        self.embeddings = embeddings or EmbeddingGenerator()

    async def search(self, query: str, k: int = 5, filters: Optional[Dict[str, Any]] = None) -> List[RAGResult]:
        store = self.store
        if store is None:
            indexer = await get_default_indexer()
            store = indexer.store
            self.embeddings = indexer.embeddings
        vector = (await self.embeddings.embed([query]))[0]
        hits = store.search(vector, k, filters)
        return [
            RAGResult(
                id=str(record.metadata.get("doc_id", record.id)),
                score=round(float(score), 4),
                snippet=record.text[:300].replace("\n", " "),
                metadata=dict(record.metadata),
            )
            for score, record in hits
        ]
