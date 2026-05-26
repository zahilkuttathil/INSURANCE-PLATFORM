"""sandbox resource - ACA Sandbox actuarial projections."""

from mcp.registry import Resource, register_resource, register_tool
from mcp.tools import projection

resource = register_resource(
    Resource(
        name="sandbox",
        description="ACA Sandbox: actuarial projections, IBNR, severity, stress testing.",
        uri_template="sandbox://projection/{claim_id}",
        schema={
            "type": "object",
            "properties": {
                "projection_id": {"type": "string"},
                "claim_id": {"type": "string"},
                "projection_type": {"type": "string"},
            },
        },
    )
)

register_tool("sandbox", projection.tool)
