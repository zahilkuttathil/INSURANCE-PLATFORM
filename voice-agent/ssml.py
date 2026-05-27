"""SSML builder for nuanced text-to-speech responses."""
from __future__ import annotations

from html import escape
from typing import Iterable


class SSMLBuilder:
    def __init__(self, voice: str = "en-US-JennyNeural") -> None:
        self.voice = voice
        self.parts: list[str] = []

    def say(self, text: str, emphasis: str | None = None, rate: str | None = None) -> "SSMLBuilder":
        content = escape(text)
        if emphasis:
            content = f'<emphasis level="{escape(emphasis)}">{content}</emphasis>'
        if rate:
            content = f'<prosody rate="{escape(rate)}">{content}</prosody>'
        self.parts.append(content)
        return self

    def pause(self, milliseconds: int = 300) -> "SSMLBuilder":
        self.parts.append(f'<break time="{int(milliseconds)}ms"/>')
        return self

    def build(self) -> str:
        body = " ".join(self.parts)
        return f'<speak version="1.0" xml:lang="en-US"><voice name="{escape(self.voice)}">{body}</voice></speak>'


def build_ssml(segments: Iterable[str], voice: str = "en-US-JennyNeural") -> str:
    builder = SSMLBuilder(voice)
    for index, segment in enumerate(segments):
        if index:
            builder.pause(250)
        builder.say(segment)
    return builder.build()
