"""Insurance Domain FSI Platform - MCP (Model Context Protocol) server package.

Exposes platform capabilities (claims, policies, glossary, sandbox, applications)
as MCP resources + tools for Copilot Studio, Foundry, and other AI agents.
"""

from mcp.server import router

__all__ = ["router"]
