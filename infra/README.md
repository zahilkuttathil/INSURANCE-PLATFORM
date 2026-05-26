# Infrastructure (Bicep) — Insurance Domain FSI Platform v2.0

This folder contains the Azure infrastructure-as-code (Bicep) for the platform.
It is owned by the **Cloud Architecture & Platform Squad** and deploys Phase 1
foundation resources: Log Analytics + App Insights, Key Vault, ACR, Cosmos DB,
PostgreSQL Flexible Server, Storage (blob + queue), a Container Apps Environment,
and one Container App per service (`api`, `frontend`, `claims-function`, `voice-agent`).

## Layout

```
infra/
├── main.bicep                  # Subscription-scoped entrypoint (creates RG + all modules)
├── modules/
│   ├── identity.bicep          # User-assigned managed identity
│   ├── monitoring.bicep        # Log Analytics + App Insights
│   ├── keyvault.bicep          # Key Vault (RBAC) + Secrets User role assignments
│   ├── secrets.bicep           # Seeds platform secrets into Key Vault
│   ├── acr.bicep               # Azure Container Registry + AcrPull assignments
│   ├── cosmos.bicep            # Cosmos DB SQL account, database, containers
│   ├── postgres.bicep          # PostgreSQL Flexible Server + database
│   ├── storage.bicep           # Storage account, blob containers, queues
│   └── containerapps.bicep     # Container Apps Environment + a single Container App
└── parameters/
    ├── dev.bicepparam
    ├── staging.bicepparam
    └── prod.bicepparam
```

## Design decisions

- **Compute: Azure Container Apps** (not AKS). Phase 1 services are stateless and
  HTTP/event-driven; Container Apps gives us Dapr-ready scaling, scale-to-zero for
  the function worker, and zero Kubernetes operational overhead. We can later
  promote to AKS by reusing the same images and Key Vault references.
- **One User-Assigned Managed Identity (UAMI)** is shared by all four apps for
  ACR pull, Key Vault Secrets User, Storage Blob/Queue Data Contributor, etc.
  This keeps role assignments tractable for Phase 1; production hardening will
  split per-service identities.
- **All secrets live in Key Vault**, surfaced into Container Apps via Key Vault
  references (`keyVaultUrl` + managed identity). No connection strings or
  passwords appear in template outputs or container env vars.
- **Cosmos uses serverless capacity** to minimize idle dev cost.
- **PostgreSQL** is Flexible Server with AAD auth enabled; the local password is
  stored in Key Vault for development convenience.
- **Naming** follows `{prefix}-{env}-{resourceType}` where the resource type
  permits hyphens. Globally-unique names (ACR, Storage, Cosmos, Postgres)
  append `uniqueString(resourceGroup().id)`.

## Prerequisites

- Azure CLI ≥ 2.61 (`az`) with the Bicep extension (`az bicep install`)
- Owner or Contributor + User Access Administrator on the target subscription
  (needed for `Microsoft.Authorization/roleAssignments`)
- A PostgreSQL admin password (12+ chars, mixed case + digits + symbols)

## Deploy

### 1) Authenticate

```powershell
az login
az account set --subscription "<your-subscription-id>"
```

### 2) Build / validate

```powershell
az bicep build --file infra\main.bicep
az deployment sub validate `
  --location eastus `
  --template-file infra\main.bicep `
  --parameters infra\parameters\dev.bicepparam `
  --parameters postgresAdminPassword=$env:POSTGRES_ADMIN_PASSWORD
```

### 3) Deploy to dev

```powershell
$env:POSTGRES_ADMIN_PASSWORD = "<strong-password>"

az deployment sub create `
  --name fsi-dev-$(Get-Date -Format yyyyMMddHHmm) `
  --location eastus `
  --template-file infra\main.bicep `
  --parameters infra\parameters\dev.bicepparam `
  --parameters postgresAdminPassword=$env:POSTGRES_ADMIN_PASSWORD
```

Deploy to staging / prod by switching the `--parameters` file. Prod deploys
should only be triggered via the `deploy-prod` GitHub Actions workflow with the
manual approval gate.

### 4) Post-deploy

After the first deployment:

1. **Push images.** The Container Apps initially run the
   `mcr.microsoft.com/k8se/quickstart` placeholder image. The GitHub Actions
   `deploy-dev.yml` workflow will build the real images, push to ACR, and
   `az containerapp update --image ...` each app.
2. **Run database migrations.**
   ```powershell
   # Pull connection string from Key Vault
   $pgConn = az keyvault secret show --vault-name <kv-name> --name postgres-connection-string --query value -o tsv
   $env:DATABASE_URL = $pgConn
   # Then run the API squad's alembic upgrade head (see api/README.md)
   ```
3. **Seed Cosmos containers.** A seeding script lives with the Backend squad
   (`api/scripts/seed_cosmos.py`). Authenticate with the UAMI or your user
   identity; the script reads `COSMOS_ENDPOINT` from the App Insights resource
   group outputs.
4. **Verify App Insights.** Open the App Insights resource (name
   `<prefix>-<env>-appi`) in the portal — Live Metrics should show traffic
   once the API container app starts receiving requests.

## Outputs

The top-level deployment surfaces these outputs (consumed by `azd` and the
GitHub Actions workflows):

- `resourceGroupName`
- `acrLoginServer`
- `keyVaultUri`
- `appInsightsName`
- `cosmosEndpoint`
- `postgresFqdn`
- `storageAccountName`
- `apiFqdn`, `frontendFqdn`, `voiceAgentFqdn`
- `userAssignedIdentityClientId`

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `RoleAssignmentExists` on re-deploy | Idempotent re-deploy already exists | Safe to ignore |
| Container App stuck pulling image | UAMI missing AcrPull on ACR | Re-run `acr` module, verify role assignment |
| Key Vault secret 403 from Container App | UAMI not Secrets User on KV | Check `keyvault` module `accessPrincipalIds` |
| Postgres password rejected | Doesn't meet complexity rules | Use 12+ chars w/ upper, lower, digit, symbol |

See also `docs/NEW_SUBSCRIPTION_BOOTSTRAP.md` for the `azd`-based onboarding flow.
