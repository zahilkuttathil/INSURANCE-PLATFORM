"""applications resource - underwriting applications."""

from mcp.registry import Resource, register_resource, register_tool
from mcp.tools import list as list_tool

resource = register_resource(
    Resource(
        name="applications",
        description="Underwriting applications and risk analysis records.",
        uri_template="applications://{application_id}",
        schema={
            "type": "object",
            "properties": {
                "application_id": {"type": "string"},
                "applicant": {"type": "string"},
                "risk_score": {"type": "number"},
                "status": {"type": "string"},
            },
            "required": ["application_id"],
        },
    )
)

register_tool("applications", list_tool.tool)
