"""Barge-in controller for interrupting TTS playback."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class BargeInController:
    playing: bool = False
    interrupted: bool = False

    def start_tts(self) -> None:
        self.playing = True
        self.interrupted = False

    def finish_tts(self) -> None:
        self.playing = False

    def on_user_audio(self, audio: bytes | str) -> bool:
        has_input = bool(audio)
        if self.playing and has_input:
            self.interrupted = True
            self.playing = False
            return True
        return False

    def reset(self) -> None:
        self.playing = False
        self.interrupted = False
