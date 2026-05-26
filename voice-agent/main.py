"""Voice Agent FastAPI app.

Exposes a WebSocket at /ws/voice that:
  - accepts binary audio frames from the client
  - echoes them back (for round-trip latency testing)
  - emits stub transcriptions via AzureSpeechAdapter
"""

from __future__ import annotations

import importlib
import json
import logging
from typing import Any, Dict

from fastapi import FastAPI, WebSocket, WebSocketDisconnect

# Use importlib because the folder name 'voice-agent' isn't a valid identifier.
_az = importlib.import_module(__package__ + ".azure_speech") if __package__ else importlib.import_module("azure_speech")
AzureSpeechAdapter = _az.AzureSpeechAdapter

logger = logging.getLogger(__name__)

app = FastAPI(title="Insurance FSI - Voice Agent", version="0.1.0")
_speech = AzureSpeechAdapter()


@app.get("/health")
async def health() -> Dict[str, Any]:
    return {"status": "ok", "speech_configured": _speech.configured}


@app.websocket("/ws/voice")
async def voice_ws(websocket: WebSocket) -> None:
    await websocket.accept()
    await websocket.send_text(
        json.dumps({"type": "ready", "speech_configured": _speech.configured})
    )
    try:
        while True:
            msg = await websocket.receive()
            if msg["type"] == "websocket.disconnect":
                break

            if "bytes" in msg and msg["bytes"] is not None:
                audio = msg["bytes"]
                # Echo audio back to client.
                await websocket.send_bytes(audio)
                # Stub transcription event.
                transcript = await _speech.transcribe(audio)
                await websocket.send_text(
                    json.dumps(
                        {
                            "type": "transcription",
                            "text": transcript.text,
                            "confidence": transcript.confidence,
                            "language": transcript.language,
                        }
                    )
                )
            elif "text" in msg and msg["text"] is not None:
                # Allow JSON control messages, e.g. {"type":"ping"}.
                try:
                    payload = json.loads(msg["text"])
                except json.JSONDecodeError:
                    payload = {"type": "raw", "text": msg["text"]}
                await websocket.send_text(json.dumps({"type": "ack", "echo": payload}))
    except WebSocketDisconnect:
        logger.info("voice client disconnected")
