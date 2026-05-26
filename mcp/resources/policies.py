"""policies resource."""

from mcp.registry import Resource, register_resource, register_tool
from mcp.tools import list as list_tool, search

resource = register_resource(
    Resource(
        name="policies",
        description="Insurance policy documents and coverage rules by persona.",
        uri_template="policies://{persona}/{policy_id}",
        schema={
            "type": "object",
            "properties": {
                "policy_id": {"type": "string"},
                "persona": {"type": "string"},
                "coverage": {"type": "object"},
            },
            "required": ["policy_id", "persona"],
        },
    )
)

register_tool("policies", search.tool)
register_tool("policies", list_tool.tool)
