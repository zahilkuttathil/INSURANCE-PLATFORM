"""Tamper-evident decision provenance records."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from typing import Any, Optional

from pydantic import BaseModel, Field, model_validator

from .redaction import redact_text


class DecisionRecord(BaseModel):
    """One rule-evaluation audit record linked to the previous record hash."""

    rule_id: str
    rule_version: str = "1.0"
    inputs_hash: str
    outcome: str
    reasoning: str
    cited_sources: list[str] = Field(default_factory=list)
    compliance_controls_evaluated: list[str] = Field(default_factory=list)
    compliance_outcome: Optional[str] = None
    framework_versions: dict[str, str] = Field(default_factory=dict)
    data_classification: str = "Confidential"
    evaluated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    previous_hash: Optional[str] = None
    record_hash: Optional[str] = None

    @property
    def explanation(self) -> str:
        return self.reasoning

    def canonical_payload(self) -> dict[str, Any]:
        return self.model_dump(mode="json", exclude={"record_hash"})

    def compute_hash(self) -> str:
        payload = json.dumps(self.canonical_payload(), sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    @model_validator(mode="after")
    def _set_hash(self) -> "DecisionRecord":
        self.reasoning = redact_text(self.reasoning)
        if self.record_hash is None:
            self.record_hash = self.compute_hash()
        return self
