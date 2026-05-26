"""MCP FastAPI router.

Exposes:
    POST /mcp/call
    POST /mcp/discover
    GET  /mcp/resources/{resource}
    GET  /mcp/tools/{resource}

All routes are gated by @agent_only.
"""

from __future__ import annotations

import logging
from typing import Any, Dict

from fastapi import APIRouter, HTTPException, Request, status
from fastapi.responses import JSONResponse
from jsonschema import ValidationError

# Side-effect: register all resources/tools at import time.
import mcp.resources  # noqa: F401
from mcp.registry import all_resources, discover, get_resource, get_tool
from mcp.security import agent_only
from mcp.types import (
    MCPCallRequest,
    MCPCallResponse,
    MCPDiscoverResponse,
    MCPError,
    ResourceDescriptor,
    ToolDescriptor,
)

logger = logging.getLogger(__name__)

router = APIRouter(tags=["mcp"])


def _error_response(
    status_code: int, code: str, message: str, resource: str = "", tool: str = ""
) -> JSONResponse:
    body = MCPCallResponse(
        status="error",
        resource=resource,
        tool=tool,
        error=MCPError(code=code, message=message),
    )
    return JSONResponse(status_code=status_code, content=body.model_dump())


@router.post("/call", response_model=MCPCallResponse)
@agent_only()
async def mcp_call(request: Request, payload: MCPCallRequest) -> Any:
    tool = get_tool(payload.resource, payload.tool)
    if tool is None:
        if get_resource(payload.resource) is None:
            return _error_response(
                status.HTTP_404_NOT_FOUND,
                "resource_not_found",
                f"Resource '{payload.resource}' not registered.",
                payload.resource,
                payload.tool,
            )
        return _error_response(
            status.HTTP_404_NOT_FOUND,
            "tool_not_found",
            f"Tool '{payload.tool}' not found on resource '{payload.resource}'.",
            payload.resource,
            payload.tool,
        )

    try:
        result: Dict[str, Any] = await tool.invoke(payload.arguments)
    except ValidationError as exc:
        return _error_response(
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            "invalid_arguments",
            str(exc),
            payload.resource,
            payload.tool,
        )
    except Exception as exc:  # noqa: BLE001
        logger.exception("MCP tool execution failed: %s.%s", payload.resource, payload.tool)
        return _error_response(
            status.HTTP_500_INTERNAL_SERVER_ERROR,
            "tool_execution_error",
            str(exc),
            payload.resource,
            payload.tool,
        )

    return MCPCallResponse(
        status="ok",
        resource=payload.resource,
        tool=payload.tool,
        result=result,
    )


@router.post("/discover", response_model=MCPDiscoverResponse)
@agent_only()
async def mcp_discover(request: Request) -> MCPDiscoverResponse:
    data = discover()
    return MCPDiscoverResponse(resources=data["resources"], tools=data["tools"])


@router.get("/resources/{resource}", response_model=ResourceDescriptor)
@agent_only()
async def mcp_get_resource(resource: str, request: Request) -> Any:
    r = get_resource(resource)
    if r is None:
        raise HTTPException(status_code=404, detail=f"Resource '{resource}' not found.")
    return r.descriptor()


@router.get("/tools/{resource}", response_model=list[ToolDescriptor])
@agent_only()
async def mcp_list_tools(resource: str, request: Request) -> Any:
    r = get_resource(resource)
    if r is None:
        raise HTTPException(status_code=404, detail=f"Resource '{resource}' not found.")
    return [t.descriptor() for t in r.tools.values()]


@router.get("/health")
async def mcp_health() -> Dict[str, Any]:
    return {
        "status": "ok",
        "resources": [r.name for r in all_resources()],
        "tool_count": sum(len(r.tools) for r in all_resources()),
    }
