"""list tool: paginated listing of resource entities from domain fixtures."""
from __future__ import annotations

from typing import Any, Dict, List

from mcp.registry import Tool
from mcp.tools._domain_data import fixture_records

INPUT_SCHEMA: Dict[str, Any] = {"type": "object", "properties": {"domain": {"type": "string"}, "status": {"type": "string", "enum": ["pending", "approved", "denied", "review"]}, "limit": {"type": "integer", "minimum": 1, "maximum": 200, "default": 50}, "cursor": {"type": "string"}}, "additionalProperties": False}
OUTPUT_SCHEMA: Dict[str, Any] = {"type": "object", "properties": {"items": {"type": "array", "items": {"type": "object"}}, "next_cursor": {"type": ["string", "null"]}, "total": {"type": "integer"}}, "required": ["items", "total"]}


def _matches(record: Dict[str, Any], args: Dict[str, Any]) -> bool:
    domain = args.get("domain")
    status = args.get("status")
    if domain and record["domain"] != domain:
        return False
    if status and record["status"] != status:
        return False
    return True


async def _invoke(args: Dict[str, Any]) -> Dict[str, Any]:
    limit = args.get("limit", 50)
    offset = int(args.get("cursor") or 0)
    rows = [r for r in fixture_records() if _matches(r, args)]
    page = rows[offset:offset + limit]
    next_offset = offset + limit
    items: List[Dict[str, Any]] = [{"id": r["id"], "claim_id": r.get("claim_id"), "application_id": r.get("application_id"), "domain": r["domain"], "status": r["status"], "amount": r.get("amount"), "policy_number": r.get("policy_number"), "source_file": r["source_file"]} for r in page]
    return {"items": items, "next_cursor": str(next_offset) if next_offset < len(rows) else None, "total": len(rows)}

tool = Tool("list", "List resource entities from domain fixtures with filters and cursor pagination.", INPUT_SCHEMA, OUTPUT_SCHEMA, _invoke, agent_only=False)
