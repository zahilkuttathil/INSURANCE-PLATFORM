"""Versioned vector index management with rollback support."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List
from uuid import uuid4

from mcp.rag.vector_store import InMemoryFAISS, VectorRecord, VectorStore


@dataclass
class IndexVersion:
    version_id: str
    records: List[VectorRecord]
    embedding_model: str
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    metadata: Dict[str, Any] = field(default_factory=dict)

    @property
    def size(self) -> int:
        return len(self.records)


class VersionedIndexManager:
    def __init__(self) -> None:
        self._versions: Dict[str, IndexVersion] = {}
        self._active_version_id: str | None = None

    def create_version(self, records: List[VectorRecord], embedding_model: str, metadata: Dict[str, Any] | None = None) -> IndexVersion:
        version = IndexVersion(
            version_id=(metadata or {}).get("version_id") or f"idx-{uuid4().hex[:12]}",
            records=list(records),
            embedding_model=embedding_model,
            metadata={"embedding_model": embedding_model, **(metadata or {})},
        )
        self._versions[version.version_id] = version
        self._active_version_id = version.version_id
        return version

    def list_versions(self) -> List[Dict[str, Any]]:
        return [self._summary(v) for v in sorted(self._versions.values(), key=lambda item: item.created_at)]

    def active(self) -> IndexVersion | None:
        return self._versions.get(self._active_version_id or "")

    def rollback(self, version_id: str | None = None) -> IndexVersion:
        if version_id is None:
            ordered = sorted(self._versions.values(), key=lambda item: item.created_at)
            if len(ordered) < 2:
                raise ValueError("No prior index version available")
            version_id = ordered[-2].version_id
        if version_id not in self._versions:
            raise KeyError(f"Index version '{version_id}' not found")
        self._active_version_id = version_id
        return self._versions[version_id]

    def as_store(self, version_id: str | None = None) -> VectorStore:
        version = self._versions.get(version_id or self._active_version_id or "")
        store = InMemoryFAISS()
        if version:
            store.add(version.records)
        return store

    def _summary(self, version: IndexVersion) -> Dict[str, Any]:
        return {
            "version_id": version.version_id,
            "active": version.version_id == self._active_version_id,
            "size": version.size,
            "embedding_model": version.embedding_model,
            "created_at": version.created_at,
            "metadata": dict(version.metadata),
        }
