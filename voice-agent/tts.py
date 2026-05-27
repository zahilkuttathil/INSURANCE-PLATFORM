"""Azure Text-to-Speech adapter with deterministic mock fallback."""
from __future__ import annotations

import asyncio
import os
from typing import Any, Optional

class AzureTTSAdapter:
    def __init__(self, key: Optional[str] = None, region: Optional[str] = None, voice: Optional[str] = None, tts_client: Any = None) -> None:
        self.key = key if key is not None else os.getenv("AZURE_SPEECH_KEY")
        self.region = region if region is not None else os.getenv("AZURE_SPEECH_REGION")
        self.voice = voice or os.getenv("AZURE_SPEECH_VOICE", "en-US-AvaMultilingualNeural")
        self.tts_client = tts_client

    @property
    def configured(self) -> bool:
        return bool(self.key and self.region)

    async def synthesize(self, text: str) -> bytes:
        if not self.configured and self.tts_client is None:
            return f"AUDIO[{self.voice}]:{text}".encode("utf-8")
        if self.tts_client is not None:
            result = await asyncio.to_thread(lambda: self.tts_client.speak_text_async(text).get())
            return getattr(result, "audio_data", b"")
        import azure.cognitiveservices.speech as speechsdk  # type: ignore
        speech_config = speechsdk.SpeechConfig(subscription=self.key, region=self.region)
        speech_config.speech_synthesis_voice_name = self.voice
        synthesizer = speechsdk.SpeechSynthesizer(speech_config=speech_config, audio_config=None)
        result = await asyncio.to_thread(lambda: synthesizer.speak_text_async(text).get())
        return getattr(result, "audio_data", b"")
