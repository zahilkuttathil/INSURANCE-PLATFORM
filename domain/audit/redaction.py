"""PII/PHI/PCI redaction helpers for safe audit log emission."""
from __future__ import annotations

import re
from typing import Any

SSN_RE = re.compile(r"\b(\d{3})[- ]?(\d{2})[- ]?(\d{4})\b")
MRN_RE = re.compile(r"\b(?:MRN|Medical Record Number)[:# ]*([A-Za-z0-9-]{4,})\b", re.IGNORECASE)
ACCOUNT_RE = re.compile(r"\b(?:acct|account|card)[:# ]*([0-9][0-9 -]{7,18}[0-9])\b", re.IGNORECASE)
EMAIL_RE = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE)


def mask_ssn(text: str) -> str:
    return SSN_RE.sub("***-**-****", text)


def mask_mrn(text: str) -> str:
    return MRN_RE.sub(lambda m: m.group(0).replace(m.group(1), "MRN-****"), text)


def mask_account_numbers(text: str) -> str:
    def repl(m: re.Match[str]) -> str:
        digits = re.sub(r"\D", "", m.group(1))
        tail = digits[-4:] if len(digits) >= 4 else "****"
        return m.group(0).replace(m.group(1), f"****{tail}")
    return ACCOUNT_RE.sub(repl, text)


def redact_text(text: str | None) -> str:
    if text is None:
        return ""
    redacted = mask_account_numbers(mask_mrn(mask_ssn(str(text))))
    return EMAIL_RE.sub("[email-redacted]", redacted)


def redact_payload(value: Any) -> Any:
    if isinstance(value, str):
        return redact_text(value)
    if isinstance(value, list):
        return [redact_payload(v) for v in value]
    if isinstance(value, tuple):
        return tuple(redact_payload(v) for v in value)
    if isinstance(value, dict):
        redacted = {}
        for k, v in value.items():
            key = str(k).lower()
            if key in {"ssn", "social_security_number", "mrn", "medical_record_number"}:
                redacted[k] = "[redacted]"
            else:
                redacted[k] = redact_payload(v)
        return redacted
    return value
