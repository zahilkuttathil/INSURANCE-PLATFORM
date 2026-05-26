"""Phase 2 voice flow tests."""
from __future__ import annotations

import asyncio
import json
import sys
from types import SimpleNamespace

from fastapi.testclient import TestClient

voice_main = sys.modules["voice_main"]
intent_classifier = sys.modules.get("intent_classifier") or __import__("intent_classifier")
transcription = sys.modules.get("transcription") or __import__("transcription")
tts = sys.modules.get("tts") or __import__("tts")


def test_intent_approve_claim_routes_payment():
    intent = intent_classifier.classify_intent("approve claim MP-0001 for 350 dollars")
    assert (intent.resource, intent.tool) == ("claims", "payment")
    assert intent.arguments["claim_id"] == "MP-0001"


def test_intent_projection_routes_sandbox():
    assert intent_classifier.classify_intent("run severity projection for CLM-9").tool == "projection"


def test_intent_define_routes_glossary_search():
    intent = intent_classifier.classify_intent("what is deductible")
    assert (intent.resource, intent.tool) == ("glossary", "search")


def test_intent_fraud_routes_fraud_score():
    assert intent_classifier.classify_intent("fraud score claim MP-0001").tool == "fraud_score"


def test_intent_list_routes_claims_list():
    intent = intent_classifier.classify_intent("show dental claims")
    assert intent.tool == "list"
    assert intent.arguments["domain"] == "dental"


def test_transcription_dependency_injected_client():
    class Future:
        def get(self):
            return SimpleNamespace(text="approve claim MP-0001", reason="ResultReason.RecognizedSpeech")
    class Recognizer:
        def recognize_once_async(self):
            return Future()
    adapter = transcription.AzureSpeechAdapter(speech_client=Recognizer())
    result = asyncio.run(adapter.transcribe(b"abc"))
    assert result.text == "approve claim MP-0001"
    assert result.confidence > 0


def test_tts_mock_returns_audio_bytes():
    adapter = tts.AzureTTSAdapter(key=None, region=None)
    audio = asyncio.run(adapter.synthesize("hello"))
    assert audio.startswith(b"AUDIO[")


def test_voice_text_utterance_invokes_mcp_tool():
    client = TestClient(voice_main.app)
    with client.websocket_connect("/ws/voice") as ws:
        json.loads(ws.receive_text())
        ws.send_text(json.dumps({"type": "utterance", "text": "approve claim MP-0001 for 350 dollars"}))
        msg = json.loads(ws.receive_text())
        assert msg["type"] == "transcription"
        assert msg["intent"]["tool"] == "payment"
        assert msg["tool_result"]["status"] == "ok"
        assert "spoken_response" in msg
