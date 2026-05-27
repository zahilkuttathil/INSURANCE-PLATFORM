"""Model lifecycle registry for production LLM deployments."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List


@dataclass
class ModelDeployment:
    model: str
    version: str
    deployment: str
    latency_ms: float = 0.0
    cost_per_1k_tokens: float = 0.0
    active: bool = False
    registered_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class ModelRegistry:
    def __init__(self) -> None:
        self._models: Dict[str, ModelDeployment] = {}
        self._history: List[str] = []

    def register(self, model: str, version: str, deployment: str, latency_ms: float = 0.0, cost_per_1k_tokens: float = 0.0, active: bool = False) -> ModelDeployment:
        key = f"{model}:{version}:{deployment}"
        record = ModelDeployment(model, version, deployment, latency_ms, cost_per_1k_tokens, active)
        self._models[key] = record
        if active:
            self.activate(key)
        return record

    def activate(self, key: str) -> ModelDeployment:
        if key not in self._models:
            raise KeyError(f"Unknown model deployment '{key}'")
        current = self.current()
        if current:
            self._history.append(self._key(current))
        for item in self._models.values():
            item.active = False
        self._models[key].active = True
        return self._models[key]

    def current(self) -> ModelDeployment | None:
        return next((model for model in self._models.values() if model.active), None)

    def previous_key(self) -> str | None:
        return self._history[-1] if self._history else None

    def list(self) -> List[Dict[str, Any]]:
        return [asdict(model) | {"key": self._key(model)} for model in self._models.values()]

    def _key(self, model: ModelDeployment) -> str:
        return f"{model.model}:{model.version}:{model.deployment}"


_DEFAULT = ModelRegistry()
_DEFAULT.register("gpt-4o", "2024-08-06", "prod-gpt4o", latency_ms=850, cost_per_1k_tokens=0.005, active=True)
_DEFAULT.register("gpt-4o-mini", "2024-07-18", "canary-mini", latency_ms=420, cost_per_1k_tokens=0.001)


def get_model_registry() -> ModelRegistry:
    return _DEFAULT
