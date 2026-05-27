"""Sliding-window text chunking."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List


@dataclass
class TextChunk:
    id: str
    doc_id: str
    text: str
    chunk_index: int
    metadata: Dict[str, Any] = field(default_factory=dict)


class SlidingWindowChunker:
    def __init__(self, chunk_size: int = 800, overlap: int = 200) -> None:
        if chunk_size <= 0:
            raise ValueError("chunk_size must be positive")
        if overlap < 0 or overlap >= chunk_size:
            raise ValueError("overlap must be >= 0 and smaller than chunk_size")
        self.chunk_size = chunk_size
        self.overlap = overlap

    def chunk_document(self, doc_id: str, text: str, metadata: Dict[str, Any] | None = None) -> List[TextChunk]:
        metadata = dict(metadata or {})
        if not text:
            return []
        chunks: List[TextChunk] = []
        step = self.chunk_size - self.overlap
        start = 0
        index = 0
        while start < len(text):
            end = min(len(text), start + self.chunk_size)
            chunk_text = text[start:end]
            chunks.append(TextChunk(id=f"{doc_id}::chunk-{index}", doc_id=doc_id, text=chunk_text, chunk_index=index, metadata={**metadata, "chunk_start": start, "chunk_end": end}))
            if end == len(text):
                break
            start += step
            index += 1
        return chunks

    def chunk_documents(self, docs: Iterable[Dict[str, Any]]) -> List[TextChunk]:
        output: List[TextChunk] = []
        for doc in docs:
            doc_id = str(doc.get("id"))
            title = doc.get("title", "")
            text = f"{title}\n{doc.get('text', '')}".strip()
            metadata = {k: v for k, v in doc.items() if k not in {"text"}}
            output.extend(self.chunk_document(doc_id, text, metadata))
        return output
