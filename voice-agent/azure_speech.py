"""Backward-compatible exports for Phase 1 imports."""
from __future__ import annotations

try:
    from .transcription import AzureSpeechAdapter, TranscriptionResult
    from .tts import AzureTTSAdapter
except Exception:  # loaded as top-level module by tests
    from transcription import AzureSpeechAdapter, TranscriptionResult  # type: ignore
    from tts import AzureTTSAdapter  # type: ignore

__all__ = ["AzureSpeechAdapter", "TranscriptionResult", "AzureTTSAdapter"]
