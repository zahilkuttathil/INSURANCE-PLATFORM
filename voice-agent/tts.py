"""Azure Text-to-Speech adapter with deterministic mock fallback."""
from __future__ import annotations

import asyncio
import hashlib
import os
from typing import Any, Dict, Optional

class AzureTTSAdapter:
    def __init__(self, key: Optional[str] = None, region: Optional[str] = None, voice: Optional[str] = None, tts_client: Any = None) -> None:
        self.key = key if key is not None else os.getenv("AZURE_SPEECH_KEY")
        self.region = region if region is not None else os.getenv("AZURE_SPEECH_REGION")
        self.voice = voice or os.getenv("AZURE_SPEECH_VOICE", "en-US-AvaMultilingualNeural")
        self.tts_client = tts_client
        self._cache: Dict[str, bytes] = {}

    @property
    def configured(self) -> bool:
        return bool(self.key and self.region)

    async def synthesize(self, text: str) -> bytes:
        cache_key = hashlib.sha256(f"{self.voice}:{text}".encode("utf-8")).hexdigest()
        if cache_key in self._cache:
            return self._cache[cache_key]
        if not self.configured and self.tts_client is None:
            audio = f"AUDIO[{self.voice}]:{text}".encode("utf-8")
        elif self.tts_client is not None:
            result = await asyncio.to_thread(lambda: self.tts_client.speak_text_async(text).get())
            audio = getattr(result, "audio_data", b"")
        else:
            import azure.cognitiveservices.speech as speechsdk  # type: ignore
            speech_config = speechsdk.SpeechConfig(subscription=self.key, region=self.region)
            speech_config.speech_synthesis_voice_name = self.voice
            synthesizer = speechsdk.SpeechSynthesizer(speech_config=speech_config, audio_config=None)
            result = await asyncio.to_thread(lambda: synthesizer.speak_text_async(text).get())
            audio = getattr(result, "audio_data", b"")
        self._cache[cache_key] = audio
        return audio
