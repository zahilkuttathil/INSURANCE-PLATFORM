"""Production RAG index health checks."""
from __future__ import annotations

import time
from datetime import datetime, timezone
from typing import Any, Dict

from mcp.rag.embeddings import EmbeddingGenerator
from mcp.rag.index_versioning import VersionedIndexManager
from mcp.rag.vector_store import VectorStore


def check_index_health(store: VectorStore, embeddings: EmbeddingGenerator | None = None, freshness_hours: float = 24.0) -> Dict[str, Any]:
    started = time.perf_counter()
    size = store.count()
    records = getattr(store, "records", [])
    dimensions = len(records[0].vector) if records else 256
    vector = [1.0] + [0.0] * max(dimensions - 1, 0)
    store.search(vector, k=1)
    latency_ms = round((time.perf_counter() - started) * 1000, 3)
    model = (embeddings or EmbeddingGenerator()).model_name
    return {"status": "healthy" if size > 0 else "empty", "size": size, "freshness_hours": freshness_hours, "query_latency_ms": latency_ms, "embedding_model": model}


def check_versioned_health(manager: VersionedIndexManager) -> Dict[str, Any]:
    active = manager.active()
    if not active:
        return {"status": "empty", "size": 0, "active_version": None}
    age_hours = (datetime.now(timezone.utc) - datetime.fromisoformat(active.created_at)).total_seconds() / 3600
    health = check_index_health(manager.as_store(), freshness_hours=round(age_hours, 3))
    health["active_version"] = active.version_id
    return health
