"""Pydantic v2 models for MCP request/response envelopes."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class MCPCallRequest(BaseModel):
    """Envelope for POST /mcp/call.

    Matches ENHANCED_REPO_PROMPT spec:
        {"resource": "claims", "tool": "analyze", "arguments": {...}}
    """

    resource: str = Field(..., description="Resource name (e.g. 'claims').")
    tool: str = Field(..., description="Tool name registered under the resource.")
    arguments: Dict[str, Any] = Field(default_factory=dict)


class MCPError(BaseModel):
    code: str
    message: str
    details: Optional[Dict[str, Any]] = None


class MCPCallResponse(BaseModel):
    status: str = Field(..., description="'ok' or 'error'.")
    resource: str
    tool: str
    result: Optional[Dict[str, Any]] = None
    error: Optional[MCPError] = None


class ToolDescriptor(BaseModel):
    name: str
    description: str
    input_schema: Dict[str, Any]
    output_schema: Dict[str, Any]
    agent_only: bool = False


class ResourceDescriptor(BaseModel):
    name: str
    description: str
    uri_template: str
    schema_: Dict[str, Any] = Field(..., alias="schema")
    tools: List[ToolDescriptor] = Field(default_factory=list)

    model_config = {"populate_by_name": True}


class MCPDiscoverResponse(BaseModel):
    server: str = "insurance-fsi-mcp"
    version: str = "1.0.0"
    resources: List[ResourceDescriptor]
    tools: List[ToolDescriptor]
