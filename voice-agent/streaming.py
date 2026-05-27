"""Continuous voice streaming protocol state machine."""
from __future__ import annotations

import time
from typing import Any, Dict, List

try:
    from .transcription import AzureSpeechAdapter, TranscriptionResult
except Exception:
    from transcription import AzureSpeechAdapter, TranscriptionResult  # type: ignore


class VoiceStreamingProtocol:
    def __init__(self, speech: AzureSpeechAdapter | None = None, silence_threshold_ms: int = 800) -> None:
        self.speech = speech or AzureSpeechAdapter()
        self.silence_threshold_ms = silence_threshold_ms
        self.audio = bytearray()
        self.chunk_count = 0
        self.last_audio_at = time.monotonic()

    async def receive_audio(self, chunk: bytes, silence_ms: int = 0) -> List[Dict[str, Any]]:
        self.audio.extend(chunk)
        self.chunk_count += 1
        self.last_audio_at = time.monotonic()
        partial_text = f"partial transcript {self.chunk_count} ({len(self.audio)} bytes)"
        events: List[Dict[str, Any]] = [{"type": "partial_transcript", "text": partial_text, "chunk_index": self.chunk_count - 1}]
        if silence_ms >= self.silence_threshold_ms:
            events.append(await self.finalize())
        return events

    async def finalize(self) -> Dict[str, Any]:
        transcript: TranscriptionResult = await self.speech.transcribe(bytes(self.audio))
        event = {"type": "final_transcript", "text": transcript.text, "confidence": transcript.confidence, "language": transcript.language, "chunks": self.chunk_count}
        self.audio.clear()
        self.chunk_count = 0
        return event
