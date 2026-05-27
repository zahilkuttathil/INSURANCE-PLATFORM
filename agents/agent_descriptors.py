"""Programmatic agent descriptors mirroring JSON manifests."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

@dataclass(frozen=True)
class AgentToolDescriptor:
    name: str
    resource: str
    requires_confirmation: bool = False

TOOLS: List[AgentToolDescriptor] = [
    AgentToolDescriptor("analyze", "claims"),
    AgentToolDescriptor("payment", "claims", True),
    AgentToolDescriptor("projection", "sandbox", True),
    AgentToolDescriptor("search", "policies/glossary"),
    AgentToolDescriptor("list", "claims/policies/applications"),
    AgentToolDescriptor("extract", "claims"),
    AgentToolDescriptor("explain", "claims"),
    AgentToolDescriptor("fraud_score", "claims"),
]

AGENTS: Dict[str, Dict[str, object]] = {
    "copilot": {"manifest": "copilot_manifest.json", "auth": "oauth2", "tools": TOOLS},
    "foundry": {"manifest": "foundry_manifest.json", "auth": "bearer", "tools": TOOLS},
    "m365": {"manifest": "m365_manifest.json", "auth": "oauth2", "tools": TOOLS},
}
