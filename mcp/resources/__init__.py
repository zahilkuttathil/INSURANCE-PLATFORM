"""MCP resource registration entry point.

Importing this package registers all resources & tools into mcp.registry.
"""

from mcp.resources import (  # noqa: F401
    applications,
    claims,
    glossary,
    policies,
    sandbox,
)
