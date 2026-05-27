from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def test_voice_priority_queue_orders_urgent_first():
    mod = load("queue")
    queue = mod.VoicePriorityQueue()
    queue.enqueue("agent", "normal", priority="normal")
    queue.enqueue("agent", "urgent", payload={"claim_type": "urgent"})
    assert queue.dequeue("agent").session_id == "urgent"


def test_voice_priority_queue_preserves_fifo_with_same_priority():
    mod = load("queue")
    queue = mod.VoicePriorityQueue()
    queue.enqueue("agent", "first", priority="normal")
    queue.enqueue("agent", "second", priority="normal")
    assert [queue.dequeue("agent").session_id, queue.dequeue("agent").session_id] == ["first", "second"]


def test_transcription_buffer_predicts_question_punctuation():
    mod = load("transcription_buffer")
    assert mod.predict_punctuation("how can I file") == "how can I file?"


def test_transcription_buffer_flushes_sentence_boundary():
    mod = load("transcription_buffer")
    buf = mod.TranscriptionBuffer(min_words=3)
    assert buf.add("what is covered") == "what is covered?"


def test_feedback_store_records_answer_flag():
    mod = load("feedback")
    store = mod.FeedbackStore()
    record = store.record("c1", True, "helpful")
    assert record.answered is True and store.export()[0]["comment"] == "helpful"


def test_ssml_generator_output_shape():
    mod = load("ssml")
    ssml = mod.SSMLBuilder().say("Important", emphasis="strong").pause(200).say("Next", rate="slow").build()
    assert ssml.startswith("<speak") and "<voice" in ssml and "<break time=\"200ms\"/>" in ssml
