"""Supported AI agent types."""

from __future__ import annotations

from enum import Enum


class AgentType(str, Enum):
    """Supported agent types — see docs/MCP_AND_AGENT_SECURITY_REFERENCE.md."""

    COPILOT = "copilot"
    FOUNDRY = "foundry"
    CUSTOM = "custom_orchestrator"
    M365 = "m365_agent"
    ANY = "*"

    @classmethod
    def parse(cls, value: str | None) -> "AgentType":
        """Tolerant parser — defaults to CUSTOM on unknown."""
        if not value:
            return cls.CUSTOM
        try:
            return cls(value)
        except ValueError:
            return cls.CUSTOM
