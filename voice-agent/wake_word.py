"""Wake-word detection stub with Porcupine-style interface."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class WakeWordEvent:
    detected: bool
    phrase: str = ""
    score: float = 0.0


class WakeWordDetector:
    def __init__(self, phrases: Iterable[str] | None = None, threshold: float = 0.75) -> None:
        self.phrases = [p.lower() for p in (phrases or ["hey insurer", "hey insurance", "insurance assistant"])]
        self.threshold = threshold

    def process_text(self, text: str) -> WakeWordEvent:
        lowered = text.lower()
        for phrase in self.phrases:
            if phrase in lowered:
                return WakeWordEvent(True, phrase, 1.0)
        return WakeWordEvent(False, "", 0.0)

    def process_audio(self, audio: bytes) -> WakeWordEvent:
        try:
            return self.process_text(audio.decode("utf-8", errors="ignore"))
        except Exception:
            return WakeWordEvent(False, "", 0.0)
