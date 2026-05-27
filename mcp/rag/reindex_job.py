"""Background RAG reindex job with idempotent progress tracking."""
from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, Iterable
from uuid import uuid4

from mcp.rag.indexer import RAGIndexer, default_documents
from mcp.rag.index_versioning import VersionedIndexManager


@dataclass
class ReindexStatus:
    job_id: str
    state: str = "queued"
    progress: float = 0.0
    message: str = "queued"
    started_at: str | None = None
    completed_at: str | None = None
    index_version_id: str | None = None
    embedding_model: str | None = None
    error: str | None = None
    tags: Dict[str, Any] = field(default_factory=dict)


class ReindexJobManager:
    def __init__(self, version_manager: VersionedIndexManager | None = None) -> None:
        self.version_manager = version_manager or VersionedIndexManager()
        self._jobs: Dict[str, ReindexStatus] = {}
        self._fingerprints: Dict[str, str] = {}

    def start(self, docs: Iterable[Dict[str, Any]] | None = None, embedding_model: str | None = None, job_id: str | None = None) -> ReindexStatus:
        doc_list = list(docs if docs is not None else default_documents())
        fingerprint = self._fingerprint(doc_list, embedding_model)
        if fingerprint in self._fingerprints:
            return self._jobs[self._fingerprints[fingerprint]]
        jid = job_id or f"reindex-{uuid4().hex[:10]}"
        status = ReindexStatus(job_id=jid, embedding_model=embedding_model, tags={"document_count": len(doc_list)})
        self._jobs[jid] = status
        self._fingerprints[fingerprint] = jid
        try:
            loop = asyncio.get_running_loop()
            loop.create_task(self._run(status, doc_list, embedding_model))
        except RuntimeError:
            asyncio.run(self._run(status, doc_list, embedding_model))
        return status

    async def run_inline(self, docs: Iterable[Dict[str, Any]] | None = None, embedding_model: str | None = None, job_id: str | None = None) -> ReindexStatus:
        status = self.start(docs, embedding_model, job_id)
        while status.state in {"queued", "running"}:
            await asyncio.sleep(0)
        return status

    def status(self, job_id: str) -> ReindexStatus | None:
        return self._jobs.get(job_id)

    async def _run(self, status: ReindexStatus, docs: list[Dict[str, Any]], embedding_model: str | None) -> None:
        status.state = "running"
        status.started_at = datetime.now(timezone.utc).isoformat()
        status.progress = 0.1
        try:
            indexer = RAGIndexer()
            if embedding_model:
                indexer.embeddings.model = embedding_model
            stats = await indexer.index_documents(docs)
            status.progress = 0.8
            version = self.version_manager.create_version(
                list(indexer.store.records),
                stats["embedding_model"],
                {"timestamp": datetime.now(timezone.utc).isoformat(), **stats},
            )
            status.index_version_id = version.version_id
            status.embedding_model = version.embedding_model
            status.state = "completed"
            status.progress = 1.0
            status.message = "completed"
            status.completed_at = datetime.now(timezone.utc).isoformat()
        except Exception as exc:  # noqa: BLE001
            status.state = "failed"
            status.error = str(exc)
            status.message = "failed"
            status.completed_at = datetime.now(timezone.utc).isoformat()

    def _fingerprint(self, docs: list[Dict[str, Any]], embedding_model: str | None) -> str:
        ids = ",".join(str(doc.get("id") or doc.get("doc_id") or i) for i, doc in enumerate(docs))
        return f"{embedding_model or 'default'}:{len(docs)}:{ids}"
