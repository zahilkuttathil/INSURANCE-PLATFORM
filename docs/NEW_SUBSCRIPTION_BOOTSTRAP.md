# New Subscription Bootstrap (azd)

Use this workflow when you need to spin up a clean copy of this project in a brand-new Azure subscription.

## Prerequisites

- Azure CLI (`az`) authenticated with `az login`
- Azure Developer CLI (`azd`)
- Python 3.10+
- Sufficient permissions on the target subscription (Owner/Contributor + role assignment rights)

## 1) Bootstrap environment values

From the repo root:

```powershell
pwsh ./scripts/bootstrap_new_subscription.ps1 `
  -EnvironmentName dev `
  -Location eastus2 `
  -SubscriptionId <your-subscription-guid>
```

What this does:

- Selects your target Azure subscription
- Creates/selects the azd environment
- Sets `AZURE_SUBSCRIPTION_ID` and `AZURE_LOCATION`
- Prompts for and stores `POSTGRESQL_ADMIN_PASSWORD` if missing

## 2) Provision and deploy

```powershell
azd up
```

Or run in two phases:

```powershell
azd provision
azd deploy
```

## 3) Optional one-shot bootstrap + provision/deploy

```powershell
# Bootstrap + provision only
pwsh ./scripts/bootstrap_new_subscription.ps1 -EnvironmentName dev -Location eastus2 -SubscriptionId <sub-id> -Provision

# Bootstrap + full up
pwsh ./scripts/bootstrap_new_subscription.ps1 -EnvironmentName dev -Location eastus2 -SubscriptionId <sub-id> -Provision -Deploy
```

## Notes

- `infra/main.parameters.json` now relies on azd environment values and Bicep defaults, avoiding hardcoded global resource names.
- `scripts/postprovision.ps1` and `scripts/postdeploy.ps1` are idempotent and read values from current env/azd env.
- If `AGENT_BACKEND` is `foundry`, post-deploy registers Azure OpenAI assistants.
- If `AGENT_BACKEND` is `foundry_workflow`, post-deploy registers Foundry workflow agents via `scripts/rebuild_foundry_workflow_agents.py`.
- If `AGENT_BACKEND` is neither Foundry mode, Foundry registration is skipped by design.
