"""Voice agent tests."""

from __future__ import annotations

import json
import sys

from fastapi.testclient import TestClient

voice_main = sys.modules["voice_main"]
azure_speech = sys.modules["azure_speech"]


def test_websocket_handshake_and_ready_message():
    client = TestClient(voice_main.app)
    with client.websocket_connect("/ws/voice") as ws:
        msg = ws.receive_text()
        data = json.loads(msg)
        assert data["type"] == "ready"
        assert "speech_configured" in data


def test_transcription_stub_returns_string():
    import asyncio

    adapter = azure_speech.AzureSpeechAdapter(key=None, region=None)
    result = asyncio.run(adapter.transcribe(b"\x00" * 16))
    assert isinstance(result.text, str)
    assert "stub-transcription" in result.text


def test_websocket_audio_round_trip_and_transcription_event():
    client = TestClient(voice_main.app)
    with client.websocket_connect("/ws/voice") as ws:
        _ready = ws.receive_text()
        ws.send_bytes(b"\x01\x02\x03\x04")
        echoed = ws.receive_bytes()
        assert echoed == b"\x01\x02\x03\x04"
        transcript_msg = json.loads(ws.receive_text())
        assert transcript_msg["type"] == "transcription"
        assert isinstance(transcript_msg["text"], str)


def test_health_endpoint():
    client = TestClient(voice_main.app)
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"
