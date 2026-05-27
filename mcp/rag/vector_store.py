"""Vector store adapters for RAG retrieval."""
from __future__ import annotations

import os
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional

import numpy as np


@dataclass
class VectorRecord:
    id: str
    vector: List[float]
    text: str
    metadata: Dict[str, Any] = field(default_factory=dict)


class VectorStore(ABC):
    @abstractmethod
    def add(self, records: Iterable[VectorRecord]) -> None:
        pass

    @abstractmethod
    def search(self, vector: List[float], k: int = 5, filters: Optional[Dict[str, Any]] = None) -> List[tuple[float, VectorRecord]]:
        pass

    @abstractmethod
    def count(self) -> int:
        pass


def _matches(metadata: Dict[str, Any], filters: Optional[Dict[str, Any]]) -> bool:
    if not filters:
        return True
    return all(metadata.get(key) == value for key, value in filters.items())


class InMemoryFAISS(VectorStore):
    def __init__(self) -> None:
        self.records: List[VectorRecord] = []
        self._faiss = None
        try:
            import faiss  # type: ignore
            self._faiss = faiss
        except Exception:
            self._faiss = None

    def add(self, records: Iterable[VectorRecord]) -> None:
        self.records.extend(records)

    def _matrix(self) -> np.ndarray:
        if not self.records:
            return np.zeros((0, 0), dtype="float32")
        matrix = np.array([r.vector for r in self.records], dtype="float32")
        norms = np.linalg.norm(matrix, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        return matrix / norms

    def search(self, vector: List[float], k: int = 5, filters: Optional[Dict[str, Any]] = None) -> List[tuple[float, VectorRecord]]:
        candidates = [(idx, rec) for idx, rec in enumerate(self.records) if _matches(rec.metadata, filters)]
        if not candidates:
            return []
        q = np.array(vector, dtype="float32")
        q_norm = np.linalg.norm(q) or 1.0
        q = q / q_norm
        matrix = np.array([rec.vector for _, rec in candidates], dtype="float32")
        norms = np.linalg.norm(matrix, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        sims = (matrix / norms) @ q
        order = np.argsort(-sims)[:k]
        return [(float(sims[i]), candidates[int(i)][1]) for i in order]

    def count(self) -> int:
        return len(self.records)


class AzureCogSearchStore(VectorStore):
    def __init__(self, endpoint: str | None = None, index_name: str | None = None, key: str | None = None) -> None:
        self.endpoint = endpoint or os.getenv("AZURE_SEARCH_ENDPOINT")
        self.index_name = index_name or os.getenv("AZURE_SEARCH_INDEX", "insurance-rag")
        self.key = key or os.getenv("AZURE_SEARCH_KEY")
        self._mock = InMemoryFAISS()

    @property
    def configured(self) -> bool:
        return bool(self.endpoint and self.key)

    def add(self, records: Iterable[VectorRecord]) -> None:
        self._mock.add(records)

    def search(self, vector: List[float], k: int = 5, filters: Optional[Dict[str, Any]] = None) -> List[tuple[float, VectorRecord]]:
        return self._mock.search(vector, k, filters)

    def count(self) -> int:
        return self._mock.count()
