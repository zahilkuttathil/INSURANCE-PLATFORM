from __future__ import annotations

import asyncio
import json
import sys

from fastapi.testclient import TestClient

voice_main = sys.modules["voice_main"]
streaming = sys.modules["streaming"]
tts = sys.modules["tts"]
observability = sys.modules["observability"]


def test_tts_audio_caching_same_text_same_bytes():
    adapter = tts.AzureTTSAdapter(key=None, region=None)
    a = asyncio.run(adapter.synthesize("hello"))
    b = asyncio.run(adapter.synthesize("hello"))
    assert a == b
    assert len(adapter._cache) == 1


def test_streaming_protocol_five_chunks_final_event():
    protocol = streaming.VoiceStreamingProtocol()
    events = []
    for _ in range(4):
        events.extend(asyncio.run(protocol.receive_audio(b"abc")))
    events.extend(asyncio.run(protocol.receive_audio(b"abc", silence_ms=900)))
    assert sum(1 for e in events if e["type"] == "partial_transcript") == 5
    assert events[-1]["type"] == "final_transcript"


def test_voice_websocket_streaming_protocol():
    client = TestClient(voice_main.app)
    with client.websocket_connect("/ws/voice") as ws:
        json.loads(ws.receive_text())
        ws.send_text(json.dumps({"type": "start", "mode": "streaming"}))
        assert json.loads(ws.receive_text())["mode"] == "streaming"
        for i in range(5):
            ws.send_text(json.dumps({"type": "audio_chunk", "data": f"chunk-{i}", "silence_ms": 900 if i == 4 else 0}))
            msg = json.loads(ws.receive_text())
            assert msg["type"] == "partial_transcript"
        final = json.loads(ws.receive_text())
        assert final["type"] == "final_transcript"
        assert "intent" in final and "tool_result" in final


def test_chat_ws_streams_tokens():
    client = TestClient(voice_main.app)
    with client.websocket_connect("/mcp/chat/ws") as ws:
        ws.send_text(json.dumps({"session_id": "ws1", "message": "What is deductible?"}))
        first = json.loads(ws.receive_text())
        assert first["type"] == "token"
        while True:
            msg = json.loads(ws.receive_text())
            if msg["type"] == "done":
                assert msg["result"]["status"] == "ok"
                break


def test_voice_span_noop_without_otel(monkeypatch):
    monkeypatch.delenv("OTEL_EXPORTER_OTLP_ENDPOINT", raising=False)
    with observability.voice_span("unit", {"path": "/ws/voice"}):
        pass


def test_health_lists_streaming_protocols():
    client = TestClient(voice_main.app)
    with client.websocket_connect("/ws/voice") as ws:
        ready = json.loads(ws.receive_text())
        assert "streaming" in ready["protocols"]


def test_simple_mode_still_accepts_utterance():
    client = TestClient(voice_main.app)
    with client.websocket_connect("/ws/voice") as ws:
        ws.receive_text()
        ws.send_text(json.dumps({"type": "utterance", "text": "what is deductible"}))
        msg = json.loads(ws.receive_text())
        assert msg["type"] == "transcription"
        assert msg["intent"]["tool"] == "search"
