"""claims resource."""

from mcp.registry import Resource, register_resource, register_tool
from mcp.tools import analyze, chat, explain, extract, fraud_score, list as list_tool, payment

resource = register_resource(
    Resource(
        name="claims",
        description="Insurance claims across all domains (medical, dental, life, property, etc.).",
        uri_template="claims://{domain}/{claim_id}",
        schema={"type": "object", "properties": {"claim_id": {"type": "string"}, "domain": {"type": "string"}, "status": {"type": "string"}, "amount": {"type": "number"}}, "required": ["claim_id", "domain"]},
    )
)

register_tool("claims", analyze.tool)
register_tool("claims", payment.tool)
register_tool("claims", list_tool.tool)
register_tool("claims", extract.tool)
register_tool("claims", explain.tool)
register_tool("claims", fraud_score.tool)
register_tool("claims", chat.tool)
