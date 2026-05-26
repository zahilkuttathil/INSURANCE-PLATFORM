# Agent Integration (Copilot Studio + Foundry)

This directory holds declarative manifests describing the Insurance FSI
Platform to AI agent runtimes. The platform itself is exposed via the MCP
server in `../mcp/`.

## Manifests

| File | Target | Purpose |
| ---- | ------ | ------- |
| `copilot_manifest.json` | Microsoft Copilot Studio | Registers platform capabilities (MCP resources/tools) as a Copilot plugin |
| `foundry_manifest.json` | Azure AI Foundry | Defines a Foundry agent that delegates to the MCP server |

## Register with Copilot Studio

1. Sign in to https://copilotstudio.microsoft.com.
2. Create a new **Copilot** ▸ **Plugins** ▸ **Custom connector**.
3. Upload `copilot_manifest.json`.
4. Configure OAuth client credentials (`scopes` listed in the manifest).
5. Smoke test: ask Copilot "Discover available insurance tools" — it should
   list `claims`, `policies`, `glossary`, `sandbox`, `applications`.

_(Screenshot placeholder: `docs/screenshots/copilot-studio-register.png`)_

## Register with Foundry

1. Open https://ai.azure.com ▸ select your project.
2. **Agents** ▸ **New agent** ▸ **Import from JSON**.
3. Upload `foundry_manifest.json`.
4. Set the `FSI_MCP_AGENT_JWT` secret (signed token for the MCP server).
5. Run a smoke prompt: "List 3 pending dental claims."

_(Screenshot placeholder: `docs/screenshots/foundry-agent-register.png`)_

## Security

All MCP calls flow through `@agent_only` (see `mcp/security.py`). Both
manifests reference the same MCP endpoint and use bearer-token auth.

## See also

- `docs/MCP_AND_AGENT_SECURITY_REFERENCE.md`
- `docs/AGENT365_VISIBILITY.md`
- `docs/VOICE_AGENT_STRATEGY.md`
