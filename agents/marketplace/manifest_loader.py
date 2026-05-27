"""Discovery and validation of installed agent manifests."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from .registry import AgentMetadata, get_registry

DEFAULT_INSTALLED_DIR = Path(__file__).resolve().parents[1] / "installed"


class ManifestLoader:
    def __init__(self, installed_dir: str | Path = DEFAULT_INSTALLED_DIR) -> None:
        self.installed_dir = Path(installed_dir)

    def manifest_paths(self) -> List[Path]:
        if not self.installed_dir.exists():
            return []
        return sorted(self.installed_dir.glob("*.json"))

    def load_manifest(self, path: str | Path) -> Dict[str, Any]:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        AgentMetadata.from_dict(data)
        return data

    def discover(self) -> List[AgentMetadata]:
        return [AgentMetadata.from_dict(self.load_manifest(path)) for path in self.manifest_paths()]

    def load_into_registry(self) -> List[AgentMetadata]:
        registry = get_registry()
        return registry.install_many(self.discover())


def discover_installed_agents(installed_dir: str | Path = DEFAULT_INSTALLED_DIR) -> List[Dict[str, Any]]:
    return [agent.to_dict() for agent in ManifestLoader(installed_dir).discover()]
