"""Agent marketplace registry and manifest loading."""

from .manifest_loader import ManifestLoader, discover_installed_agents
from .registry import AgentMetadata, AgentRegistry, get_registry

__all__ = ["AgentMetadata", "AgentRegistry", "ManifestLoader", "discover_installed_agents", "get_registry"]
