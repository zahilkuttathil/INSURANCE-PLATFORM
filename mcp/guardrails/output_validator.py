"""Output validation for LLM responses."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any, Iterable, Mapping

from jsonschema import Draft7Validator

CONTROL_RE = re.compile(r"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]")
CITATION_RE = re.compile(r"\[([^\]\n]{1,120})\]")


@dataclass(frozen=True)
class ValidationResult:
    valid: bool
    text: str
    errors: list[str]


class OutputValidator:
    def strip_control_chars(self, text: str) -> str:
        return CONTROL_RE.sub("", text)

    def validate(self, content: str, expected_schema: Mapping[str, Any] | None = None, allowed_citations: Iterable[str] | None = None) -> ValidationResult:
        errors: list[str] = []
        cleaned = self.strip_control_chars(content)
        if expected_schema is not None:
            try:
                payload = json.loads(cleaned)
                schema_errors = sorted(Draft7Validator(dict(expected_schema)).iter_errors(payload), key=lambda e: e.path)
                errors.extend(e.message for e in schema_errors)
            except Exception as exc:
                errors.append(f"invalid_json: {exc}")
        if allowed_citations is not None:
            allowed = set(str(c) for c in allowed_citations)
            for raw in CITATION_RE.findall(cleaned):
                citation = raw.strip()
                if citation.startswith("REDACTED_") or (" " in citation and not citation.startswith("rule://")):
                    continue
                if citation not in allowed:
                    errors.append(f"fabricated_citation: {citation}")
        return ValidationResult(valid=not errors, text=cleaned, errors=errors)

    def assert_valid(self, content: str, expected_schema: Mapping[str, Any] | None = None, allowed_citations: Iterable[str] | None = None) -> str:
        result = self.validate(content, expected_schema, allowed_citations)
        if not result.valid:
            raise ValueError("; ".join(result.errors))
        return result.text
