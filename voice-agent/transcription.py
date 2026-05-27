"""Azure Speech transcription adapter with dependency-injected SDK client."""
from __future__ import annotations

import asyncio
import os
from dataclasses import dataclass
from typing import Any, AsyncIterator, Optional

@dataclass
class TranscriptionResult:
    text: str
    confidence: float
    language: str = "en-US"

class AzureSpeechAdapter:
    def __init__(self, key: Optional[str] = None, region: Optional[str] = None, speech_client: Any = None, voice: Optional[str] = None) -> None:
        self.key = key if key is not None else os.getenv("AZURE_SPEECH_KEY")
        self.region = region if region is not None else os.getenv("AZURE_SPEECH_REGION")
        self.voice = voice or os.getenv("AZURE_SPEECH_VOICE", "en-US-AvaMultilingualNeural")
        self.speech_client = speech_client

    @property
    def configured(self) -> bool:
        return bool(self.key and self.region)

    def _build_recognizer(self) -> Any:
        if self.speech_client is not None:
            return self.speech_client
        import azure.cognitiveservices.speech as speechsdk  # type: ignore
        speech_config = speechsdk.SpeechConfig(subscription=self.key, region=self.region)
        speech_config.speech_recognition_language = "en-US"
        audio_config = speechsdk.audio.AudioConfig(use_default_microphone=True)
        return speechsdk.SpeechRecognizer(speech_config=speech_config, audio_config=audio_config)

    async def transcribe(self, audio_bytes: bytes) -> TranscriptionResult:
        if not self.configured and self.speech_client is None:
            return TranscriptionResult(text=f"[stub-transcription:{len(audio_bytes)}bytes]", confidence=0.0)
        recognizer = self._build_recognizer()
        future = recognizer.recognize_once_async()
        result = await asyncio.to_thread(future.get)
        text = getattr(result, "text", "") or ""
        reason = str(getattr(result, "reason", ""))
        confidence = 0.9 if text and "RecognizedSpeech" in reason else (0.8 if text else 0.0)
        return TranscriptionResult(text=text, confidence=confidence)

    async def transcribe_streaming(self, chunks: AsyncIterator[bytes]) -> AsyncIterator[TranscriptionResult]:
        buffer = bytearray()
        index = 0
        async for chunk in chunks:
            buffer.extend(chunk)
            index += 1
            if not self.configured and self.speech_client is None:
                yield TranscriptionResult(text=f"partial transcript {index} ({len(buffer)} bytes)", confidence=0.1)
        if buffer:
            yield await self.transcribe(bytes(buffer))
