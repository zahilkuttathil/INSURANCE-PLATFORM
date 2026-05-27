from __future__ import annotations

import json
import sys

from fastapi.testclient import TestClient

voice_main = sys.modules["voice_main"]
wake_word = sys.modules["wake_word"]
conversation_manager = sys.modules["conversation_manager"]
barge_in = sys.modules["barge_in"]


def test_wake_word_triggers_on_phrase():
    event = wake_word.WakeWordDetector().process_text("hey insurer I need help")
    assert event.detected and event.phrase == "hey insurer"


def test_wake_word_ignores_unrelated_text():
    assert not wake_word.WakeWordDetector().process_text("hello there").detected


def test_conversation_manager_fills_slots_and_confirms():
    mgr = conversation_manager.ConversationManager()
    turn = mgr.handle("file medical claim MP-0001 for 125")
    assert turn.state.value == "confirmation"
    assert mgr.slots["claim_id"] == "MP-0001" and mgr.slots["amount"] == 125


def test_conversation_manager_asks_missing_claim_id():
    mgr = conversation_manager.ConversationManager()
    turn = mgr.handle("what is my claim status")
    assert "claim ID" in turn.prompt


def test_conversation_manager_executes_after_yes():
    mgr = conversation_manager.ConversationManager()
    mgr.handle("file medical claim MP-0001 for 125")
    turn = mgr.handle("yes proceed")
    assert turn.ready_to_execute and turn.state.value == "execution"


def test_barge_in_interrupts_tts():
    ctrl = barge_in.BargeInController()
    ctrl.start_tts()
    assert ctrl.on_user_audio(b"stop") and ctrl.interrupted and not ctrl.playing


def test_voice_ready_advertises_phase4_features():
    client = TestClient(voice_main.app)
    with client.websocket_connect("/ws/voice") as ws:
        ready = json.loads(ws.receive_text())
        assert {"wake_word", "barge_in", "conversation_manager"} <= set(ready["features"])


def test_voice_response_includes_conversation_and_wake_word():
    client = TestClient(voice_main.app)
    with client.websocket_connect("/ws/voice") as ws:
        ws.receive_text()
        ws.send_text(json.dumps({"type":"utterance","text":"hey insurer what is deductible"}))
        msg = json.loads(ws.receive_text())
        assert msg["wake_word"]["detected"] is True
        assert "conversation" in msg
