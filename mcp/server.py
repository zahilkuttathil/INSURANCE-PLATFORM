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

from fastapi import APIRouter, HTTPException, Query, Request, status
from fastapi.responses import JSONResponse
from jsonschema import ValidationError

# Side-effect: register all resources/tools at import time.
import mcp.resources  # noqa: F401
from agents.marketplace.manifest_loader import ManifestLoader
from agents.marketplace.registry import get_registry as get_agent_registry
from mcp.analytics.conversation_metrics import get_conversation_store
from mcp.cost.tracker import CostTracker
from mcp.evals.runner import EvalRunner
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


def _require_admin(request: Request) -> None:
    agent = getattr(request.state, "agent_identity", None)
    role = request.headers.get("X-Agent-Role", "")
    if role.lower() == "admin" or (agent and "admin" in getattr(agent, "scopes", [])):
        return
    raise HTTPException(status_code=403, detail="Admin agent role required.")


@router.post("/evals/run")
@agent_only()
async def mcp_run_eval(request: Request, payload: Dict[str, Any]) -> Dict[str, Any]:
    _require_admin(request)
    suite = payload.get("suite_name") or payload.get("suite")
    if not suite:
        raise HTTPException(status_code=422, detail="suite_name is required")
    return (await EvalRunner().arun(str(suite))).model_dump()


@router.get("/cost/summary")
@agent_only()
async def mcp_cost_summary(request: Request, from_: str | None = Query(default=None, alias="from"), to: str | None = None, agent_id: str | None = None) -> Dict[str, Any]:
    _require_admin(request)
    return CostTracker().summary(from_ts=from_, to_ts=to, agent_id=agent_id)


@router.get("/agents")
@agent_only()
async def mcp_list_agents(request: Request) -> Dict[str, Any]:
    registry = get_agent_registry()
    ManifestLoader().load_into_registry()
    agents = registry.list()
    return {"count": len(agents), "agents": agents}


@router.post("/agents/{agent_id}/invoke")
@agent_only()
async def mcp_invoke_agent(agent_id: str, request: Request, payload: Dict[str, Any]) -> Dict[str, Any]:
    registry = get_agent_registry()
    ManifestLoader().load_into_registry()
    try:
        result = await registry.invoke(agent_id, payload)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"agent_id": agent_id, "result": result}


@router.get("/analytics/conversations")
@agent_only()
async def mcp_conversation_analytics(request: Request, from_: str | None = Query(default=None, alias="from"), to: str | None = None) -> Dict[str, Any]:
    _require_admin(request)
    store = get_conversation_store()
    return {"summary": store.summary(from_, to), "conversations": store.list(from_, to)}


@router.get("/health")
async def mcp_health() -> Dict[str, Any]:
    return {
        "status": "ok",
        "resources": [r.name for r in all_resources()],
        "tool_count": sum(len(r.tools) for r in all_resources()),
    }
