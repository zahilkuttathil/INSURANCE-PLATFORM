"""Voice Agent FastAPI app with simple and streaming MCP invocation."""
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
_streaming = _load("streaming")
_wake_word = _load("wake_word")
_conversation = _load("conversation_manager")
_barge_in = _load("barge_in")

AzureSpeechAdapter = _transcription.AzureSpeechAdapter
AzureTTSAdapter = _tts_mod.AzureTTSAdapter
classify_intent = _intents.classify_intent
VoiceStreamingProtocol = _streaming.VoiceStreamingProtocol
WakeWordDetector = _wake_word.WakeWordDetector
ConversationManager = _conversation.ConversationManager
BargeInController = _barge_in.BargeInController

logger = logging.getLogger(__name__)
app = FastAPI(title="Insurance FSI - Voice Agent", version="0.3.0")
_speech = AzureSpeechAdapter()
_tts = AzureTTSAdapter()
_wake = WakeWordDetector()
_barge = BargeInController()
_conversations: Dict[str, Any] = {}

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
    if tool_name == "chat":
        return payload.get("answer", "I answered the chat request.")[:240]
    if tool_name == "fraud_score":
        return f"The fraud score is {payload.get('score')} with {len(payload.get('indicators', []))} indicators."
    if tool_name == "explain":
        return payload.get("explanation", "I generated an explanation.")[:240]
    return f"The {tool_name} request completed."

async def _handle_transcript(text: str, confidence: float = 1.0, language: str = "en-US", session_id: str = "default") -> Dict[str, Any]:
    wake = _wake.process_text(text)
    intent = classify_intent(text)
    manager = _conversations.setdefault(session_id, ConversationManager())
    convo = manager.handle(text, intent)
    tool_result = await _call_mcp(intent.resource, intent.tool, intent.arguments)
    spoken = _spoken(intent.tool, tool_result)
    _barge.start_tts()
    _barge.finish_tts()
    conversation = {"state": getattr(convo.state, "value", str(convo.state)), "prompt": convo.prompt, "slots": convo.slots, "ready_to_execute": convo.ready_to_execute}
    return {"type": "transcription", "text": text, "confidence": confidence, "language": language, "wake_word": wake.__dict__, "conversation": conversation, "intent": intent.__dict__, "tool_result": tool_result, "spoken_response": spoken}

@app.get("/health")
async def health() -> Dict[str, Any]:
    return {"status": "ok", "speech_configured": _speech.configured, "tts_configured": _tts.configured, "wake_word_phrases": _wake.phrases, "barge_in": True}

@app.websocket("/ws/voice")
async def voice_ws(websocket: WebSocket) -> None:
    await websocket.accept()
    await websocket.send_text(json.dumps({"type": "ready", "speech_configured": _speech.configured, "protocols": ["simple", "streaming"], "features": ["wake_word", "barge_in", "conversation_manager"]}))
    audio_buffer = bytearray()
    mode = "simple"
    stream = VoiceStreamingProtocol(_speech)
    try:
        while True:
            msg = await websocket.receive()
            if msg["type"] == "websocket.disconnect":
                break
            if msg.get("bytes") is not None:
                audio = msg["bytes"]
                if mode == "streaming":
                    for event in await stream.receive_audio(audio):
                        await websocket.send_text(json.dumps(event))
                else:
                    audio_buffer.extend(audio)
                    await websocket.send_bytes(audio)
                    transcript = await _speech.transcribe(bytes(audio_buffer))
                    await websocket.send_text(json.dumps(await _handle_transcript(transcript.text, transcript.confidence, transcript.language)))
                    audio_buffer.clear()
            elif msg.get("text") is not None:
                try:
                    payload = json.loads(msg["text"])
                except json.JSONDecodeError:
                    payload = {"type": "utterance", "text": msg["text"]}
                if payload.get("type") == "start" and payload.get("mode") == "streaming":
                    mode = "streaming"
                    await websocket.send_text(json.dumps({"type": "ack", "mode": mode}))
                elif mode == "streaming" and payload.get("type") in {"audio", "audio_chunk"}:
                    chunk = (payload.get("data") or "").encode("utf-8")
                    for event in await stream.receive_audio(chunk, int(payload.get("silence_ms", 0))):
                        if event["type"] == "final_transcript":
                            final = await _handle_transcript(event["text"], event.get("confidence", 0.0), event.get("language", "en-US"))
                            event.update({"intent": final["intent"], "tool_result": final["tool_result"], "spoken_response": final["spoken_response"]})
                        await websocket.send_text(json.dumps(event))
                elif mode == "streaming" and payload.get("type") in {"silence", "utterance_end"}:
                    event = await stream.finalize()
                    final = await _handle_transcript(event["text"], event.get("confidence", 0.0), event.get("language", "en-US"))
                    event.update({"intent": final["intent"], "tool_result": final["tool_result"], "spoken_response": final["spoken_response"]})
                    await websocket.send_text(json.dumps(event))
                elif payload.get("type") in {"utterance", "utterance_end"}:
                    text = payload.get("text") or ""
                    await websocket.send_text(json.dumps(await _handle_transcript(text)))
                else:
                    await websocket.send_text(json.dumps({"type": "ack", "echo": payload}))
    except WebSocketDisconnect:
        logger.info("voice client disconnected")

@app.websocket("/mcp/chat/ws")
async def chat_ws(websocket: WebSocket) -> None:
    await websocket.accept()
    try:
        while True:
            payload = json.loads(await websocket.receive_text())
            session_id = payload.get("session_id", "voice-chat")
            message = payload.get("message", "")
            result = await _call_mcp("claims", "chat", {"session_id": session_id, "message": message, "context": payload.get("context", {})})
            answer = result.get("result", {}).get("answer", "") if result.get("status") == "ok" else result.get("error", "")
            for token in answer.split():
                await websocket.send_text(json.dumps({"type": "token", "text": token + " "}))
            await websocket.send_text(json.dumps({"type": "done", "result": result}))
    except WebSocketDisconnect:
        logger.info("chat client disconnected")
