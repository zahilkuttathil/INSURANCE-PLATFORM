"""Centralized input validation and sanitization helpers."""
from __future__ import annotations

import re
from typing import Any
from pydantic import BaseModel, field_validator

SQLI_PATTERNS = [re.compile(p, re.I) for p in [r"\bunion\s+select\b", r"\bdrop\s+table\b", r"\binsert\s+into\b", r"\bdelete\s+from\b", r"--", r"/\*", r"\bor\s+1\s*=\s*1\b"]]
XSS_PATTERNS = [re.compile(p, re.I) for p in [r"<\s*script\b", r"javascript\s*:", r"on\w+\s*=", r"<\s*iframe\b"]]
PATH_PATTERNS = [re.compile(p) for p in [r"\.\.[\\/]", r"(^|[\\/])\.\.($|[\\/])", r"%2e%2e", r"~[\\/]"]]

def validate_safe_string(value: str) -> str:
    candidate = value.strip() if isinstance(value, str) else value
    if not isinstance(candidate, str):
        return candidate
    for patterns, label in ((SQLI_PATTERNS, "SQL injection"), (XSS_PATTERNS, "XSS"), (PATH_PATTERNS, "path traversal")):
        if any(p.search(candidate) for p in patterns):
            raise ValueError(f"Potential {label} payload rejected")
    return candidate

def sanitize_value(value: Any) -> Any:
    if isinstance(value, str):
        return validate_safe_string(value)
    if isinstance(value, list):
        return [sanitize_value(v) for v in value]
    if isinstance(value, dict):
        return {sanitize_value(k): sanitize_value(v) for k, v in value.items()}
    return value

class SanitizedModel(BaseModel):
    @field_validator("*", mode="before", check_fields=False)
    @classmethod
    def _sanitize_strings(cls, value: Any) -> Any:
        return sanitize_value(value)
