# Infrastructure (Bicep) — Insurance Domain FSI Platform v2.0

This folder contains the Azure infrastructure-as-code for the platform. Phase 3 extends the hardened foundation with KEDA autoscaling, Service Bus workflows, disaster recovery, budgets, audit policy, and chaos validation.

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
│   ├── servicebus.bicep            # queue workflow + DLQ/poison routing
│   ├── geo_replication.bicep       # prod DR replicas
│   ├── budgets.bicep               # monthly Azure Budgets
│   ├── audit_logs.bicep            # 365-day subscription audit diagnostics
│   ├── azure_policy.bicep          # audit-only compliance policies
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


## Autoscaling

Container Apps use environment-aware KEDA settings:

| App | Rule | Dev/staging min-max | Prod min-max | Replica size |
|---|---|---:|---:|---|
| API | HTTP concurrency 50 | 1-5 | 2-20 | 0.5 CPU/1Gi non-prod, 2 CPU/4Gi prod |
| Frontend | HTTP concurrency 100 | 1-3 | 2-10 | 0.5 CPU/1Gi non-prod, 2 CPU/4Gi prod |
| Claims function | Service Bus `claim-ingest` target 10 msgs/replica | 1-30 | 1-30 | same |
| Voice agent | HTTP concurrency 20 | 1-10 | 1-10 | same |

Prod Container Apps run `activeRevisionsMode=Multiple` for blue/green and canary traffic.

## Service Bus workflow

`servicebus.bicep` creates an environment-tiered namespace: Basic for dev, Standard for staging, Premium for prod. Queues are `claim-ingest`, `claim-decisioned`, `payment-events`, and `webhook-deliveries`. Each queue has max delivery count 10 and dead-letter-on-expiration. Standard/Premium environments auto-forward dead letters to `poison-messages`; Basic dev keeps native DLQs because Basic does not support auto-forwarding.

## Disaster recovery and backups

Prod enables Cosmos continuous backup (30-day platform maximum tier) plus a paired-region Cosmos read location and PostgreSQL read replica through `geo_replication.bicep`. PostgreSQL backup retention is 35 days in prod and 7 days in dev. RPO target is 15 minutes; RTO target is 60 minutes for application failover.

## Budgets and cost reports

Monthly Azure Budgets are deployed per environment: dev `$500`, staging `$1500`, prod `$5000` placeholder. Alerts fire at 80%, 100%, and forecasted 120% to `budgetContactEmails`. Export consumption locally with:

```powershell
scripts\cost-report.ps1 -OutputPath cost-report-last-30-days.csv
```

## Chaos validation

Local chaos scenarios live in `tests\chaos` and cover DB drops, Blob 503 storms, Cosmos 429 throttling, MCP crash, and network partitions:

```powershell
python tests\chaos\chaos_runner.py cosmos-throttle-429 --duration 60
```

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
  Prod --> BlueGreen[Blue/green revision]
  BlueGreen --> Canary[10% -> 50% -> 100% canary gates]
  Canary --> ProdSmoke[Smoke + synthetic tests]
  ProdSmoke -->|fail| ProdRollback[Activate previous prod revisions]
```

## Validate locally

```powershell
az bicep build --file infra\main.bicep
az bicep build-params --file infra\parameters\dev.bicepparam
az bicep build-params --file infra\parameters\staging.bicepparam
az bicep build-params --file infra\parameters\prod.bicepparam
docker compose -f docker-compose.yml -f docker-compose.dev.yml config -q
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
