# MCP Server — Insurance Domain FSI Platform

Model Context Protocol server exposing platform capabilities (claims, policies,
glossary, sandbox, applications) to AI agents (Copilot Studio, Foundry, M365).

## Endpoints

| Method | Path | Description |
| ------ | ---- | ----------- |
| POST | `/mcp/call` | Invoke a tool on a resource |
| POST | `/mcp/discover` | List all resources, tools, and schemas |
| GET | `/mcp/resources/{resource}` | Resource schema |
| GET | `/mcp/tools/{resource}` | Tools for a resource |
| GET | `/mcp/health` | Liveness probe (open) |

All routes (except `/health`) are gated by `@agent_only`.

## Resources & Tools

- **claims** — `analyze`, `payment` *(agent-only)*, `list`
- **policies** — `search`, `list`
- **glossary** — `search`
- **sandbox** — `projection` *(agent-only)*
- **applications** — `list`

## Envelope

```json
POST /mcp/call
{"resource":"claims","tool":"analyze","arguments":{"claim_id":"CLM-1","domain":"dental"}}
```

Response:

```json
{"status":"ok","resource":"claims","tool":"analyze","result":{...}}
```

## Auth

Provide one of:

- `Authorization: Bearer <jwt>` — verified against `MCP_JWT_PUBLIC_KEY`
- `X-Agent-ID: <id>` + `X-Agent-Type: copilot|foundry|...`
- `X-MCP-Client: <client>`

Env vars: `MCP_JWT_PUBLIC_KEY`, `MCP_JWT_AUDIENCE`, `MCP_JWT_ISSUER`,
`MCP_JWT_ALGORITHM`, `MCP_ALLOW_UNVERIFIED`.

## Tests

```powershell
pytest mcp/tests -q
```
