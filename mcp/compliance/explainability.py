"""Structured explainability records for LLM-driven decisions."""
from __future__ import annotations

import hashlib
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List


@dataclass
class ExplainabilityRecord:
    trace_id: str
    model: str
    prompt_hash: str
    rag_chunks: List[Dict[str, Any]]
    rule_citations: List[str]
    decision: str | None = None
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    @classmethod
    def create(cls, trace_id: str, model: str, prompt: str, rag_chunks: List[Dict[str, Any]], rule_citations: List[str], decision: str | None = None) -> "ExplainabilityRecord":
        return cls(trace_id, model, hashlib.sha256(prompt.encode("utf-8")).hexdigest(), rag_chunks, rule_citations, decision)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class ExplainabilityStore:
    def __init__(self) -> None:
        self.records: Dict[str, ExplainabilityRecord] = {}

    def persist(self, record: ExplainabilityRecord) -> ExplainabilityRecord:
        required = [record.trace_id, record.model, record.prompt_hash]
        if not all(required) or record.rag_chunks is None or record.rule_citations is None:
            raise ValueError("Explainability record missing required fields")
        self.records[record.trace_id] = record
        return record

    def get(self, trace_id: str) -> ExplainabilityRecord | None:
        return self.records.get(trace_id)


_DEFAULT_STORE = ExplainabilityStore()


def get_explainability_store() -> ExplainabilityStore:
    return _DEFAULT_STORE
