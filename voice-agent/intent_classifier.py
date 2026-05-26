"""Keyword-based voice intent router to MCP tool calls."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Dict

@dataclass
class ToolIntent:
    resource: str
    tool: str
    arguments: Dict[str, Any] = field(default_factory=dict)
    confidence: float = 0.7

CLAIM_RE = re.compile(r"\b((?:CLM|MP|DEN|RX|LIFE)-?[A-Z0-9-]+|\d{3,})\b", re.I)
AMOUNT_RE = re.compile(r"\$?([0-9]+(?:\.[0-9]{2})?)")

def _claim_id(text: str) -> str:
    m = CLAIM_RE.search(text)
    if not m:
        return "CLM-VOICE"
    value = m.group(1).upper()
    return value if "-" in value else f"CLM-{value}"

def classify_intent(text: str) -> ToolIntent:
    lower = text.lower()
    cid = _claim_id(text)
    if any(w in lower for w in ["pay", "payment", "approve", "reimburse"]):
        args: Dict[str, Any] = {"claim_id": cid, "reason": "voice approval"}
        amount = AMOUNT_RE.search(text)
        if amount and not cid.endswith(amount.group(1)):
            args["amount"] = float(amount.group(1))
        return ToolIntent("claims", "payment", args, 0.86)
    if any(w in lower for w in ["explain", "why", "reason"]):
        return ToolIntent("claims", "explain", {"claim_id": cid, "decision": "needs_review", "domain": "medical_professional"}, 0.8)
    if "fraud" in lower or "suspicious" in lower:
        return ToolIntent("claims", "fraud_score", {"claim_id": cid, "domain": "medical_professional"}, 0.82)
    if "extract" in lower or "document" in lower:
        return ToolIntent("claims", "extract", {"document_text": text, "claim_id": cid}, 0.75)
    if any(w in lower for w in ["project", "projection", "forecast", "monte carlo", "severity"]):
        return ToolIntent("sandbox", "projection", {"projection_type": "severity", "claim_id": cid}, 0.83)
    if any(w in lower for w in ["search", "find", "define", "what is"]):
        resource = "glossary" if any(w in lower for w in ["define", "what is", "meaning"]) else "policies"
        query = re.sub(CLAIM_RE, "", text).strip()
        return ToolIntent(resource, "search", {"query": query or text, "top_k": 3}, 0.78)
    if "list" in lower or "show" in lower:
        domain = "dental" if "dental" in lower else "medical_professional"
        return ToolIntent("claims", "list", {"domain": domain, "limit": 5}, 0.74)
    return ToolIntent("claims", "analyze", {"claim_id": cid, "domain": "medical_professional"}, 0.65)
