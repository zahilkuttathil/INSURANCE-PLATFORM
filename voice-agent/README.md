# Voice Agent

FastAPI WebSocket voice agent for transcribe → classify intent → invoke MCP in-process → respond. Azure Speech/TTS are used only when `AZURE_SPEECH_KEY` and `AZURE_SPEECH_REGION` are set; otherwise deterministic mocks run locally.

## Run

```powershell
cd voice-agent
pip install -r requirements.txt
uvicorn main:app --reload --port 8080
# from repo root also works with: uvicorn voice-agent.main:app --port 8080
```

## Demo with wscat

```powershell
npx wscat -c ws://localhost:8080/ws/voice
> {"type":"utterance","text":"approve claim MP-0001 for 350 dollars"}
```

The JSON response includes `transcript`, `intent`, `tool_result`, and `spoken_response`.

## Phase 3 streaming voice protocol

The `/ws/voice` endpoint supports two modes:

1. **Simple compatibility mode** (default): send bytes or `{ "type": "utterance", "text": "..." }`; receive one transcription/tool result.
2. **Streaming mode**: first send `{ "type": "start", "mode": "streaming" }`, then send audio chunks as bytes or `{ "type": "audio_chunk", "data": "...", "silence_ms": 0 }`. The server emits `partial_transcript` events and, after `{ "type": "silence" }` or `silence_ms >= 800`, emits `final_transcript` with intent and MCP result.

Azure Speech and TTS are enabled by `AZURE_SPEECH_KEY` plus `AZURE_SPEECH_REGION`; otherwise deterministic mocks are used. TTS caches audio bytes by text/voice hash.

Streaming chat tokens are available at `/mcp/chat/ws` with `{ "session_id": "demo", "message": "Explain claim MP-0001" }`.

## Phase 4 conversation enhancements

- `wake_word.py` provides a Porcupine-style stub that triggers on phrases such as "hey insurer".
- `conversation_manager.py` tracks multi-turn state: intent → slot filling → confirmation → execution.
- `barge_in.py` lets incoming user audio interrupt in-progress TTS playback.
- `/ws/voice` ready events advertise `wake_word`, `barge_in`, and `conversation_manager` features.

## Phase 5 production polish

- `queue.py` adds per-agent priority queues so urgent claims jump the line.
- `transcription_buffer.py` predicts punctuation and detects sentence boundaries.
- `feedback.py` captures "did this answer your question?" responses for offline training.
- `ssml.py` builds nuanced TTS with pacing, emphasis, and pauses.
