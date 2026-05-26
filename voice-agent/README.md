# Voice Agent (Phase 1)

Foundation for the platform's voice agent. WebSocket-first design backed by
the Azure Speech SDK (stubbed in Phase 1 — see `azure_speech.py`).

## Run locally

```powershell
pip install -r requirements.txt
uvicorn voice_agent.main:app --reload --port 8080
```

WebSocket: `ws://localhost:8080/ws/voice`

Health: `GET /health`.

## Env

- `AZURE_SPEECH_KEY`
- `AZURE_SPEECH_REGION`
- `AZURE_SPEECH_VOICE` (default `en-US-AvaMultilingualNeural`)

## Docker

```powershell
docker build -t fsi-voice-agent voice-agent
docker run -p 8080:8080 fsi-voice-agent
```

## Notes

Folder name `voice-agent` is hyphenated for filesystem readability; importable
as `voice_agent` via the Dockerfile copy step and via `tests/conftest.py`
sys.path manipulation in the test suite.
