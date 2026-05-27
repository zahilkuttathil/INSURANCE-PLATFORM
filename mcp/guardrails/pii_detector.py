"""PII detection and redaction before LLM prompts."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Dict, List, Tuple


@dataclass(frozen=True)
class PIIFinding:
    kind: str
    value: str
    start: int
    end: int


class PIIDetector:
    PATTERNS: Dict[str, re.Pattern[str]] = {
        "ssn": re.compile(r"(?<!\d)\d{3}-\d{2}-\d{4}(?!\d)|\bSSN[:# ]+\d{3}[- ]?\d{2}[- ]?\d{4}\b", re.I),
        "mrn": re.compile(r"\b(?:MRN|medical record(?: number)?)[-:# ]+[A-Z0-9-]{5,20}\b", re.I),
        "npi": re.compile(r"\b(?:NPI[-:# ]*)?\d{10}\b", re.I),
        "credit_card": re.compile(r"\b(?:\d[ -]*?){13,19}\b"),
        "email": re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{1,}\b", re.I),
        "phone": re.compile(r"(?<!\d)(?:\+?1[-. ]?)?(?:\(?\d{3}\)?[-. ]?)\d{3}[-. ]?\d{4}(?!\d)"),
    }

    def __init__(self, use_spacy: bool = True) -> None:
        self._nlp = None
        if use_spacy:
            try:
                import spacy  # type: ignore
                self._nlp = spacy.load("en_core_web_sm")
            except Exception:
                self._nlp = None

    def find(self, text: str) -> List[PIIFinding]:
        findings: List[PIIFinding] = []
        for kind, pattern in self.PATTERNS.items():
            for match in pattern.finditer(text):
                if kind == "credit_card" and not self._valid_cardish(match.group(0)):
                    continue
                findings.append(PIIFinding(kind, match.group(0), match.start(), match.end()))
        if self._nlp is not None:
            try:
                for ent in self._nlp(text).ents:
                    if ent.label_ in {"PERSON", "GPE", "LOC"}:
                        findings.append(PIIFinding(ent.label_.lower(), ent.text, ent.start_char, ent.end_char))
            except Exception:
                pass
        return sorted(findings, key=lambda f: (f.start, -(f.end - f.start)))

    def redact(self, text: str) -> Tuple[str, List[PIIFinding]]:
        findings = self.find(text)
        if not findings:
            return text, []
        pieces: List[str] = []
        pos = 0
        last_end = -1
        for f in findings:
            if f.start < last_end:
                continue
            pieces.append(text[pos:f.start])
            pieces.append(f"[REDACTED_{f.kind.upper()}]")
            pos = f.end
            last_end = f.end
        pieces.append(text[pos:])
        return "".join(pieces), findings

    @staticmethod
    def _valid_cardish(value: str) -> bool:
        digits = re.sub(r"\D", "", value)
        if len(digits) < 13 or len(set(digits)) == 1:
            return False
        total = 0
        for i, ch in enumerate(digits[::-1]):
            n = int(ch)
            if i % 2:
                n *= 2
                if n > 9:
                    n -= 9
            total += n
        return total % 10 == 0
