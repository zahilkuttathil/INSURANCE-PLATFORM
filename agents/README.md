# Agent Registration

Manifests in this directory register all 8 MCP tools: `analyze`, `payment`, `projection`, `search`, `list`, `extract`, `explain`, and `fraud_score`.

## Environment values

Set `FSI_MCP_BASE_URL`, `AZURE_TENANT_ID`, `FSI_MCP_AGENT_JWT`, OAuth client ID/secret, and optional `FSI_AGENT_ICON_URL`.

## Copilot Studio

1. Import `copilot_manifest.json` as a plugin/custom connector.
2. Configure OAuth authorization-code flow and requested scopes.
3. Confirm prompts are enabled for payment/approval/projection.

## Azure AI Foundry

1. Create/import an agent from `foundry_manifest.json`.
2. Store `FSI_MCP_AGENT_JWT` as a project secret.
3. Use GPT-4o for analysis and GPT-3.5 for list/search routing.

## Microsoft 365 Copilot

1. Package `m365_manifest.json` with `copilot_manifest.json`.
2. Upload through Teams Toolkit or the M365 admin center.
3. Validate OAuth consent and run: “Analyze claim MP-0001.”

## Phase 5 marketplace and publication

- Installed marketplace manifests live in `agents/installed/*.json`.
- CLI lifecycle: `python -m agents.marketplace.cli list|install|uninstall|verify`.
- Publication adapters mock safely without credentials and publish to Copilot Studio, Foundry, and M365 when keys are configured.
- Run all publication adapters with `scripts\publish-all-agents.ps1`.
