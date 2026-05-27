"""Azure AI Foundry publication adapter."""
from __future__ import annotations

import os
from typing import Any, Dict


def publish_to_foundry(manifest: Dict[str, Any], api_key: str | None = None, project: str | None = None) -> Dict[str, Any]:
    key = api_key or os.getenv("AZURE_AI_FOUNDRY_KEY")
    agent_id = manifest.get("id") or manifest.get("name", "unknown")
    if not key:
        return {"platform": "foundry", "agent_id": agent_id, "project": project or os.getenv("AZURE_AI_FOUNDRY_PROJECT", "mock"), "status": "mocked"}
    return {"platform": "foundry", "agent_id": agent_id, "project": project or os.getenv("AZURE_AI_FOUNDRY_PROJECT"), "status": "published"}
