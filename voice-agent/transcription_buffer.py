"""Smarter transcription buffering with punctuation and boundary hints."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import List

_TERMINAL = re.compile(r"[.!?]$")
_QUESTION_STARTS = ("who", "what", "when", "where", "why", "how", "can", "could", "would", "is", "are", "did")


@dataclass
class TranscriptionBuffer:
    min_words: int = 4
    words: List[str] = field(default_factory=list)

    def add(self, text: str) -> str | None:
        self.words.extend(text.strip().split())
        if self.is_sentence_boundary(text):
            return self.flush()
        return None

    def is_sentence_boundary(self, text: str = "") -> bool:
        current = " ".join(self.words) or text.strip()
        return bool(_TERMINAL.search(current.strip())) or len(self.words) >= self.min_words and current.lower().split()[0] in _QUESTION_STARTS

    def flush(self) -> str:
        sentence = " ".join(self.words).strip()
        self.words.clear()
        return predict_punctuation(sentence)


def predict_punctuation(text: str) -> str:
    stripped = text.strip()
    if not stripped:
        return stripped
    if _TERMINAL.search(stripped):
        return stripped
    first = stripped.split()[0].lower()
    return stripped + ("?" if first in _QUESTION_STARTS else ".")
