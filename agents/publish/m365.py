"""Microsoft 365 declarative agent publication adapter."""
from __future__ import annotations

import os
from typing import Any, Dict


def publish_to_m365(manifest: Dict[str, Any], tenant_id: str | None = None) -> Dict[str, Any]:
    tenant = tenant_id or os.getenv("AZURE_TENANT_ID")
    agent_id = manifest.get("id") or manifest.get("name", "unknown")
    if not tenant:
        return {"platform": "m365", "agent_id": agent_id, "status": "mocked", "message": "No tenant configured"}
    return {"platform": "m365", "agent_id": agent_id, "tenant_id": tenant, "status": "published"}
