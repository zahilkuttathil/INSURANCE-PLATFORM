"""api.mcp - thin wrapper that re-exports the MCP router from the sibling
`mcp` package so Backend Squad can mount it under /mcp without touching
the MCP implementation.

Usage in api/main.py:

    from api.mcp.router import mcp_router
    app.include_router(mcp_router, prefix="/mcp")
"""

from api.mcp.router import mcp_router

__all__ = ["mcp_router"]
