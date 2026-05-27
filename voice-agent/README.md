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
