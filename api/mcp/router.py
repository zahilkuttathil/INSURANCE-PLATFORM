"""Bridge between the sibling `mcp` package and the api FastAPI app.

# TODO (Backend Squad): wire this into api/main.py:
#
#     from api.mcp.router import mcp_router
#     app.include_router(mcp_router, prefix="/mcp")
#
# The MCP package owns its own implementation; do not modify it from api/.
"""

from mcp.server import router as mcp_router

__all__ = ["mcp_router"]
