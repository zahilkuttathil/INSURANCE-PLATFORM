# Infrastructure (Bicep) — Insurance Domain FSI Platform v2.0

This folder contains the Azure infrastructure-as-code for the platform. Phase 2 hardens the Phase 1 foundation with per-service managed identities, production private networking, Front Door/WAF, native backups, diagnostics, and alerting.

## Layout

```text
infra/
├── main.bicep
├── dashboards/main_dashboard.json
├── modules/
│   ├── identity.bicep              # per-service UAMIs
│   ├── network.bicep               # VNet + cae/pe/pg subnets
│   ├── private_endpoints.bicep     # Postgres, Cosmos, Storage PEs + DNS
│   ├── frontdoor.bicep             # Azure Front Door Standard + WAF
│   ├── backup.bicep                # central backup policy outputs
│   ├── monitoring.bicep            # LA/App Insights, web tests, alerts
│   └── ... data and app modules
└── parameters/{dev,staging,prod}.bicepparam
```

## Managed identities

Each Container App has its own UAMI:

| Service | Identity | Data-plane access |
|---|---|---|
| API | `*-api-uami` | Key Vault Secrets User, Storage Blob Data Contributor, Cosmos DB Data Contributor |
| Frontend | `*-frontend-uami` | ACR pull only |
| Claims function | `*-claims-function-uami` | Key Vault Secrets User, Storage Blob/Queue Data Contributor, Cosmos DB Data Contributor |
| Voice agent | `*-voice-agent-uami` | Key Vault Secrets User |

All identities receive AcrPull on ACR. Frontend intentionally receives no Key Vault or data-service roles.

## Private endpoints and networking

`enablePrivateEndpoints=true` creates:

- VNet `*-vnet`
- `cae-subnet` delegated to Container Apps
- `pe-subnet` for Private Endpoints
- `pg-subnet` reserved/delegated for future PostgreSQL private access
- Private Endpoints + DNS zones for PostgreSQL, Cosmos DB SQL, Storage Blob, and Storage Queue

Prod enables private endpoints by default in `parameters/prod.bicepparam`.

## Monitoring stack

`monitoring.bicep` provisions Log Analytics and workspace-based Application Insights. Data modules attach diagnostic settings for PostgreSQL, Cosmos DB, and Storage. Alerts cover high error rate, DB connection failures, Key Vault access denied, and ACR push failures. Import `dashboards/main_dashboard.json` into Azure Portal dashboards as a starter operational view.

## Deployment flow

```mermaid
flowchart TD
  PR[Pull request] --> CI[build.yml quality gates]
  CI --> Merge[Merge to main]
  Merge --> Dev[deploy-dev what-if + deploy]
  Dev --> Smoke[Smoke tests /health + /openapi.json]
  Smoke -->|pass| Staging[deploy-staging + integration tests]
  Smoke -->|fail| Rollback[Activate previous Container App revisions]
  Staging --> Prod[Manual deploy-prod]
  Prod --> ProdSmoke[Smoke tests]
  ProdSmoke -->|fail| ProdRollback[Activate previous prod revisions]
```

## Validate locally

```powershell
az bicep build --file infra\main.bicep
az bicep build-params --file infra\parameters\dev.bicepparam
az bicep build-params --file infra\parameters\staging.bicepparam
az bicep build-params --file infra\parameters\prod.bicepparam
docker compose -f docker-compose.yml -f docker-compose.dev.yml config
```

## Deploy

```powershell
$env:POSTGRES_ADMIN_PASSWORD = '<strong-password>'
az deployment sub what-if `
  --location eastus `
  --template-file infra\main.bicep `
  --parameters infra\parameters\dev.bicepparam `
  --parameters postgresAdminPassword=$env:POSTGRES_ADMIN_PASSWORD `
  --no-pretty-print
```
