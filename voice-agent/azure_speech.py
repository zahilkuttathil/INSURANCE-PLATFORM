"""Azure Speech SDK adapter (stub).

Real implementation will use `azure-cognitiveservices-speech` with keys from env:
    AZURE_SPEECH_KEY
    AZURE_SPEECH_REGION
    AZURE_SPEECH_VOICE (default en-US-AvaMultilingualNeural)

For Phase 1 this module returns deterministic stubs so the WebSocket layer can
be exercised end-to-end without cloud credentials.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class TranscriptionResult:
    text: str
    confidence: float
    language: str = "en-US"


class AzureSpeechAdapter:
    def __init__(
        self,
        key: Optional[str] = None,
        region: Optional[str] = None,
        voice: Optional[str] = None,
    ) -> None:
        self.key = key or os.getenv("AZURE_SPEECH_KEY")
        self.region = region or os.getenv("AZURE_SPEECH_REGION")
        self.voice = voice or os.getenv(
            "AZURE_SPEECH_VOICE", "en-US-AvaMultilingualNeural"
        )

    @property
    def configured(self) -> bool:
        return bool(self.key and self.region)

    async def transcribe(self, audio_bytes: bytes) -> TranscriptionResult:
        """Return a transcription. Stubbed when SDK creds absent."""
        if not self.configured:
            return TranscriptionResult(
                text=f"[stub-transcription:{len(audio_bytes)}bytes]",
                confidence=0.0,
            )
        # Real SDK invocation would go here.
        return TranscriptionResult(text="(real transcription pending)", confidence=0.9)

    async def synthesize(self, text: str) -> bytes:
        """Return audio bytes for the given text. Stubbed without creds."""
        if not self.configured:
            return f"AUDIO[{self.voice}]:{text}".encode("utf-8")
        return b"\x00" * 1024  # placeholder PCM bytes
