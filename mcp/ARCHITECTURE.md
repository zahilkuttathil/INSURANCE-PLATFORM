# MCP Architecture

```mermaid
sequenceDiagram
    participant Agent
    participant MCP as MCP FastAPI Router
    participant Auth as @agent_only
    participant Registry
    participant Tool
    participant Domain as domain.rules / domain.test_data
    Agent->>MCP: POST /mcp/call
    MCP->>Auth: verify JWT or agent headers
    Auth-->>MCP: AgentIdentity
    MCP->>Registry: get_tool(resource, tool)
    Registry-->>MCP: Tool descriptor/invoker
    MCP->>Tool: validate JSON schema + invoke(args)
    Tool->>Domain: in-process imports and fixture/reference reads
    Domain-->>Tool: decisions/calculations/data
    Tool-->>MCP: result payload
    MCP-->>Agent: MCPCallResponse
```

No MCP tool calls `api/` over HTTP; Phase 2 adapters remain testable in-process.
