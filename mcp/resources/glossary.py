"""glossary resource."""

from mcp.registry import Resource, register_resource, register_tool
from mcp.tools import qa, search

resource = register_resource(
    Resource(
        name="glossary",
        description="Insurance industry term definitions per persona/domain.",
        uri_template="glossary://{persona}/{term}",
        schema={
            "type": "object",
            "properties": {
                "term": {"type": "string"},
                "persona": {"type": "string"},
                "definition": {"type": "string"},
            },
            "required": ["term"],
        },
    )
)

register_tool("glossary", search.tool)
register_tool("glossary", qa.tool)
