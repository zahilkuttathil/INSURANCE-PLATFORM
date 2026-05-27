"""Voice Agent FastAPI app with end-to-end MCP invocation."""
from __future__ import annotations

import importlib
import json
import logging
from typing import Any, Dict

from fastapi import FastAPI, WebSocket, WebSocketDisconnect


def _load(module: str):
    if __package__:
        try:
            return importlib.import_module(f"{__package__}.{module}")
        except Exception:
            pass
    return importlib.import_module(module)

_transcription = _load("transcription")
_tts_mod = _load("tts")
_intents = _load("intent_classifier")

AzureSpeechAdapter = _transcription.AzureSpeechAdapter
AzureTTSAdapter = _tts_mod.AzureTTSAdapter
classify_intent = _intents.classify_intent

logger = logging.getLogger(__name__)
app = FastAPI(title="Insurance FSI - Voice Agent", version="0.2.0")
_speech = AzureSpeechAdapter()
_tts = AzureTTSAdapter()

async def _call_mcp(resource: str, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
    import mcp.resources  # noqa: F401
    from mcp.registry import get_tool
    tool = get_tool(resource, tool_name)
    if tool is None:
        return {"status": "error", "error": f"Unknown MCP tool {resource}/{tool_name}"}
    try:
        return {"status": "ok", "resource": resource, "tool": tool_name, "result": await tool.invoke(arguments)}
    except Exception as exc:  # noqa: BLE001
        logger.exception("voice MCP call failed")
        return {"status": "error", "resource": resource, "tool": tool_name, "error": str(exc)}

def _spoken(tool_name: str, result: Dict[str, Any]) -> str:
    if result.get("status") != "ok":
        return "I could not complete that request. Please try again or contact support."
    payload = result.get("result", {})
    if tool_name == "payment":
        return f"Payment {payload.get('payment_id')} was initiated for {payload.get('amount')} dollars."
    if tool_name == "list":
        return f"I found {payload.get('total', 0)} matching records."
    if tool_name == "projection":
        return f"The projected expected value is {payload.get('expected_value')} dollars."
    if tool_name == "search":
        return f"I found {len(payload.get('results', []))} relevant results."
    if tool_name == "fraud_score":
        return f"The fraud score is {payload.get('score')} with {len(payload.get('indicators', []))} indicators."
    if tool_name == "explain":
        return payload.get("explanation", "I generated an explanation.")[:240]
    return f"The {tool_name} request completed."

@app.get("/health")
async def health() -> Dict[str, Any]:
    return {"status": "ok", "speech_configured": _speech.configured, "tts_configured": _tts.configured}

@app.websocket("/ws/voice")
async def voice_ws(websocket: WebSocket) -> None:
    await websocket.accept()
    await websocket.send_text(json.dumps({"type": "ready", "speech_configured": _speech.configured}))
    audio_buffer = bytearray()
    try:
        while True:
            msg = await websocket.receive()
            if msg["type"] == "websocket.disconnect":
                break
            if msg.get("bytes") is not None:
                audio = msg["bytes"]
                audio_buffer.extend(audio)
                await websocket.send_bytes(audio)
                transcript = await _speech.transcribe(bytes(audio_buffer))
                intent = classify_intent(transcript.text)
                tool_result = await _call_mcp(intent.resource, intent.tool, intent.arguments)
                spoken = _spoken(intent.tool, tool_result)
                await websocket.send_text(json.dumps({"type": "transcription", "text": transcript.text, "confidence": transcript.confidence, "language": transcript.language, "intent": intent.__dict__, "tool_result": tool_result, "spoken_response": spoken}))
                audio_buffer.clear()
            elif msg.get("text") is not None:
                try:
                    payload = json.loads(msg["text"])
                except json.JSONDecodeError:
                    payload = {"type": "utterance", "text": msg["text"]}
                if payload.get("type") in {"utterance", "utterance_end"}:
                    text = payload.get("text") or ""
                    transcript = _transcription.TranscriptionResult(text=text, confidence=1.0)
                    intent = classify_intent(transcript.text)
                    tool_result = await _call_mcp(intent.resource, intent.tool, intent.arguments)
                    spoken = _spoken(intent.tool, tool_result)
                    await websocket.send_text(json.dumps({"type": "transcription", "text": transcript.text, "confidence": transcript.confidence, "language": transcript.language, "intent": intent.__dict__, "tool_result": tool_result, "spoken_response": spoken}))
                else:
                    await websocket.send_text(json.dumps({"type": "ack", "echo": payload}))
    except WebSocketDisconnect:
        logger.info("voice client disconnected")
