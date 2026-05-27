"""One-command rollback for model deployments."""
from __future__ import annotations

from typing import Any, Dict

from mcp.llm.registry import ModelRegistry, get_model_registry


def rollback_model(registry: ModelRegistry | None = None) -> Dict[str, Any]:
    reg = registry or get_model_registry()
    previous = reg.previous_key()
    if not previous:
        raise ValueError("No previous model deployment to roll back to")
    active = reg.activate(previous)
    return {"rolled_back_to": previous, "active": active.deployment, "model": active.model, "version": active.version}
