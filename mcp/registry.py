"""Central registry of MCP resources & tools.

Resources and tools register themselves at import time via
`register_resource` / `register_tool`.
"""

from __future__ import annotations

from typing import Any, Awaitable, Callable, Dict, List, Optional

from jsonschema import Draft7Validator, ValidationError

from mcp.observability.tracing import get_tracer
from mcp.types import ResourceDescriptor, ToolDescriptor

ToolInvoker = Callable[[Dict[str, Any]], Awaitable[Dict[str, Any]]]


class Tool:
    def __init__(
        self,
        name: str,
        description: str,
        input_schema: Dict[str, Any],
        output_schema: Dict[str, Any],
        invoker: ToolInvoker,
        agent_only: bool = False,
    ) -> None:
        self.name = name
        self.description = description
        self.input_schema = input_schema
        self.output_schema = output_schema
        self.invoker = invoker
        self.agent_only = agent_only
        self._validator = Draft7Validator(input_schema)

    def validate(self, args: Dict[str, Any]) -> None:
        errors = sorted(self._validator.iter_errors(args), key=lambda e: e.path)
        if errors:
            raise ValidationError("; ".join(e.message for e in errors))

    async def invoke(self, args: Dict[str, Any]) -> Dict[str, Any]:
        self.validate(args)
        with get_tracer().span(f"mcp.tool.{self.name}", {"tool": self.name, "agent_only": self.agent_only, "tokens_in": len(str(args)), "tokens_out": 0}) as span:
            result = await self.invoker(args)
            try:
                span.set_attribute("tokens_out", len(str(result)))
            except Exception:
                pass
            return result

    def descriptor(self) -> ToolDescriptor:
        return ToolDescriptor(
            name=self.name,
            description=self.description,
            input_schema=self.input_schema,
            output_schema=self.output_schema,
            agent_only=self.agent_only,
        )


class Resource:
    def __init__(
        self,
        name: str,
        description: str,
        uri_template: str,
        schema: Dict[str, Any],
    ) -> None:
        self.name = name
        self.description = description
        self.uri_template = uri_template
        self.schema = schema
        self.tools: Dict[str, Tool] = {}

    def add_tool(self, tool: Tool) -> None:
        self.tools[tool.name] = tool

    def descriptor(self) -> ResourceDescriptor:
        return ResourceDescriptor(
            name=self.name,
            description=self.description,
            uri_template=self.uri_template,
            schema=self.schema,
            tools=[t.descriptor() for t in self.tools.values()],
        )


_RESOURCES: Dict[str, Resource] = {}


def register_resource(resource: Resource) -> Resource:
    _RESOURCES[resource.name] = resource
    return resource


def register_tool(resource_name: str, tool: Tool) -> Tool:
    if resource_name not in _RESOURCES:
        raise KeyError(f"Resource '{resource_name}' must be registered before tools.")
    _RESOURCES[resource_name].add_tool(tool)
    return tool


def get_resource(name: str) -> Optional[Resource]:
    return _RESOURCES.get(name)


def get_tool(resource: str, tool: str) -> Optional[Tool]:
    r = _RESOURCES.get(resource)
    if not r:
        return None
    return r.tools.get(tool)


def all_resources() -> List[Resource]:
    return list(_RESOURCES.values())


def discover() -> Dict[str, Any]:
    resources = [r.descriptor() for r in _RESOURCES.values()]
    tools: List[ToolDescriptor] = []
    for r in _RESOURCES.values():
        tools.extend(t.descriptor() for t in r.tools.values())
    return {"resources": resources, "tools": tools}


def reset() -> None:
    """Test-only: clear the registry."""
    _RESOURCES.clear()
