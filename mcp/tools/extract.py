"""extract tool: structured extraction from claim document text."""
from __future__ import annotations

import re
from typing import Any, Dict

from mcp.registry import Tool

INPUT_SCHEMA: Dict[str, Any] = {"type": "object", "properties": {"document_text": {"type": "string", "minLength": 1}, "claim_id": {"type": "string"}, "domain": {"type": "string"}}, "required": ["document_text"], "additionalProperties": False}
OUTPUT_SCHEMA: Dict[str, Any] = {"type": "object", "properties": {"claim_id": {"type": "string"}, "fields": {"type": "object"}, "confidence": {"type": "number"}, "warnings": {"type": "array", "items": {"type": "string"}}}, "required": ["fields", "confidence"]}


def _match(pattern: str, text: str) -> str | None:
    m = re.search(pattern, text, re.IGNORECASE)
    return m.group(1).strip() if m else None


async def _invoke(args: Dict[str, Any]) -> Dict[str, Any]:
    text = args["document_text"]
    amount = _match(r"(?:amount|billed|total)[:\s$]*([0-9]+(?:\.[0-9]{2})?)", text)
    claim_id = args.get("claim_id") or _match(r"\b((?:CLM|MP|DEN|RX|LIFE)-[A-Z0-9-]+)\b", text) or "CLM-EXTRACTED"
    fields = {
        "claim_id": claim_id,
        "domain": args.get("domain") or ("pharmacy" if re.search(r"\bNDC\b|pharmacy", text, re.I) else "medical_professional"),
        "policy_number": _match(r"policy(?: number)?[:\s]*([A-Z0-9-]+)", text),
        "member_name": _match(r"member[:\s]*([A-Z ,.'-]+)", text),
        "total_billed": float(amount) if amount else None,
        "procedure_code": _match(r"(?:CPT|CDT|HCPCS|code)[:\s]*([A-Z0-9]{4,8})", text),
    }
    warnings = ["Azure Document Intelligence is mocked in Phase 2; verify extracted fields before payment."]
    confidence = 0.82 if amount or fields["procedure_code"] else 0.55
    return {"claim_id": claim_id, "fields": fields, "confidence": confidence, "warnings": warnings}

tool = Tool("extract", "[AGENT-ONLY] Extract structured claim fields from document text (Phase 2 mock).", INPUT_SCHEMA, OUTPUT_SCHEMA, _invoke, agent_only=True)
