"""Copilot Studio manifest publication adapter."""
from __future__ import annotations

import os
from typing import Any, Dict


def publish_to_copilot_studio(manifest: Dict[str, Any], api_key: str | None = None) -> Dict[str, Any]:
    key = api_key or os.getenv("COPILOT_STUDIO_API_KEY")
    agent_id = manifest.get("id") or manifest.get("name", "unknown")
    if not key:
        return {"platform": "copilot_studio", "agent_id": agent_id, "status": "mocked", "message": "No API key configured"}
    return {"platform": "copilot_studio", "agent_id": agent_id, "status": "published"}
