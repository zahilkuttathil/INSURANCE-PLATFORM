"""RAG index construction over policy/reference and fixture claim documents."""
from __future__ import annotations

from typing import Any, Dict, Iterable, List

from mcp.rag.chunker import SlidingWindowChunker, TextChunk
from mcp.rag.embeddings import EmbeddingGenerator
from mcp.rag.vector_store import InMemoryFAISS, VectorRecord, VectorStore
from mcp.tools._domain_data import reference_documents


class RAGIndexer:
    def __init__(self, store: VectorStore | None = None, chunker: SlidingWindowChunker | None = None, embeddings: EmbeddingGenerator | None = None) -> None:
        self.store = store or InMemoryFAISS()
        self.chunker = chunker or SlidingWindowChunker()
        self.embeddings = embeddings or EmbeddingGenerator()
        self.last_index_stats: Dict[str, Any] = {"documents": 0, "chunks": 0, "embedding_model": self.embeddings.model_name}

    async def index_documents(self, docs: Iterable[Dict[str, Any]] | None = None) -> Dict[str, Any]:
        doc_list = list(docs if docs is not None else reference_documents())
        chunks = self.chunker.chunk_documents(doc_list)
        if not chunks:
            self.last_index_stats = {"documents": len(doc_list), "chunks": 0, "embedding_model": self.embeddings.model_name}
            return self.last_index_stats
        vectors = await self.embeddings.embed([chunk.text for chunk in chunks])
        records: List[VectorRecord] = []
        for chunk, vector in zip(chunks, vectors):
            metadata = {
                **chunk.metadata,
                "doc_id": chunk.doc_id,
                "source_doc": chunk.doc_id,
                "chunk_index": chunk.chunk_index,
                "embedding_model": self.embeddings.model_name,
            }
            records.append(VectorRecord(id=chunk.id, vector=vector, text=chunk.text, metadata=metadata))
        self.store.add(records)
        self.last_index_stats = {"documents": len(doc_list), "chunks": len(chunks), "embedding_model": self.embeddings.model_name}
        return self.last_index_stats


def default_documents() -> List[Dict[str, Any]]:
    return reference_documents()
