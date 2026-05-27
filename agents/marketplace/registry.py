"""In-process registry for installed insurance agents."""
from __future__ import annotations

import importlib
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable, Dict, Iterable, List


@dataclass
class AgentMetadata:
    id: str
    name: str
    description: str
    capabilities: List[str] = field(default_factory=list)
    version: str = "1.0.0"
    publisher: str = "Insurance Domain FSI"
    install_date: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    endpoint: str | None = None
    entrypoint: str | None = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AgentMetadata":
        required = {"id", "name", "description"}
        missing = sorted(required - set(data))
        if missing:
            raise ValueError(f"Manifest missing required fields: {', '.join(missing)}")
        return cls(
            id=str(data["id"]),
            name=str(data["name"]),
            description=str(data["description"]),
            capabilities=list(data.get("capabilities", [])),
            version=str(data.get("version", "1.0.0")),
            publisher=str(data.get("publisher", "Insurance Domain FSI")),
            install_date=str(data.get("install_date") or datetime.now(timezone.utc).isoformat()),
            endpoint=data.get("endpoint"),
            entrypoint=data.get("entrypoint"),
        )

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class AgentRegistry:
    def __init__(self) -> None:
        self._agents: Dict[str, AgentMetadata] = {}
        self._handlers: Dict[str, Callable[[Dict[str, Any]], Dict[str, Any]]] = {}

    def install(self, manifest: Dict[str, Any] | AgentMetadata) -> AgentMetadata:
        agent = manifest if isinstance(manifest, AgentMetadata) else AgentMetadata.from_dict(manifest)
        self._agents[agent.id] = agent
        return agent

    def install_many(self, manifests: Iterable[Dict[str, Any] | AgentMetadata]) -> List[AgentMetadata]:
        return [self.install(manifest) for manifest in manifests]

    def uninstall(self, agent_id: str) -> bool:
        existed = agent_id in self._agents
        self._agents.pop(agent_id, None)
        self._handlers.pop(agent_id, None)
        return existed

    def list(self) -> List[Dict[str, Any]]:
        return [agent.to_dict() for agent in sorted(self._agents.values(), key=lambda a: a.id)]

    def get(self, agent_id: str) -> AgentMetadata | None:
        return self._agents.get(agent_id)

    def verify(self, agent_id: str | None = None) -> Dict[str, Any]:
        agents = [self._agents[agent_id]] if agent_id and agent_id in self._agents else list(self._agents.values())
        checks = []
        for agent in agents:
            checks.append({
                "id": agent.id,
                "valid": bool(agent.id and agent.name and agent.description and agent.version),
                "capabilities": len(agent.capabilities),
            })
        return {"valid": all(item["valid"] for item in checks), "agents": checks, "count": len(checks)}

    def register_handler(self, agent_id: str, handler: Callable[[Dict[str, Any]], Dict[str, Any]]) -> None:
        if agent_id not in self._agents:
            raise KeyError(f"Agent '{agent_id}' is not installed")
        self._handlers[agent_id] = handler

    async def invoke(self, agent_id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        agent = self.get(agent_id)
        if agent is None:
            raise KeyError(f"Agent '{agent_id}' is not installed")
        handler = self._handlers.get(agent_id) or self._load_entrypoint(agent)
        if handler:
            result = handler(payload)
            return result if isinstance(result, dict) else {"result": result}
        return {"agent_id": agent.id, "status": "accepted", "capabilities": agent.capabilities, "input": payload}

    def _load_entrypoint(self, agent: AgentMetadata) -> Callable[[Dict[str, Any]], Dict[str, Any]] | None:
        if not agent.entrypoint:
            return None
        module_name, _, attr = agent.entrypoint.partition(":")
        if not module_name or not attr:
            raise ValueError("entrypoint must be module:function")
        fn = getattr(importlib.import_module(module_name), attr)
        self._handlers[agent.id] = fn
        return fn


_REGISTRY = AgentRegistry()


def get_registry() -> AgentRegistry:
    return _REGISTRY
