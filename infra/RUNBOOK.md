# Operations runbook

## Roll back a failed deployment

1. Find the last known-good active revision:
   ```powershell
   az containerapp revision list --name fsi-prod-api --resource-group fsi-prod-rg --query "[?properties.active].name"
   ```
2. Activate it:
   ```powershell
   az containerapp revision activate --name fsi-prod-api --resource-group fsi-prod-rg --revision <revision-name>
   ```
3. Repeat for `frontend` and `voice-agent` if their smoke tests failed.

Deploy workflows automatically capture the previous active revision before update and reactivate it on smoke-test failure.

## Rotate secrets

1. Update the secret in Key Vault:
   ```powershell
   az keyvault secret set --vault-name <kv> --name <secret> --value <new-value>
   ```
2. Restart affected Container Apps so Key Vault references refresh:
   ```powershell
   az containerapp revision restart --name fsi-prod-api --resource-group fsi-prod-rg --revision <active-revision>
   ```
3. Verify `/health` and relevant service logs.

## Scale services

```powershell
az containerapp update --name fsi-prod-api --resource-group fsi-prod-rg --min-replicas 2 --max-replicas 10
```

Use App Insights request rate and Container Apps replica metrics to justify changes. Claims function min replicas stay at 1 and scale on `claim-ingest` queue depth; tune only after reviewing Service Bus lag and Container Apps replica metrics.

## Investigate failed deployments

1. Open the workflow run and inspect `Bicep what-if`, `Deploy infra`, `Update Container Apps`, and `Smoke test` logs.
2. Check Container App revision status:
   ```powershell
   az containerapp revision list --name fsi-prod-api --resource-group fsi-prod-rg -o table
   ```
3. Query logs:
   ```kusto
   ContainerAppConsoleLogs_CL
   | where ContainerAppName_s has "api"
   | order by TimeGenerated desc
   ```
4. Check platform alerts: high error rate, DB connection failures, Key Vault access denied, ACR push failures.
5. If a bad image was deployed, rollback first, then investigate.

## Private endpoint checks

```powershell
az network private-endpoint list --resource-group fsi-prod-rg -o table
az network private-dns zone list --resource-group fsi-prod-rg -o table
```

Confirm DNS resolves `privatelink` names from inside the VNet-integrated Container Apps environment.


## Disaster recovery

### Targets

| Tier | RPO | RTO | Notes |
|---|---:|---:|---|
| Prod | 15 minutes | 60 minutes | Cosmos paired read region, PostgreSQL read replica, Storage RAGRS, 35-day PostgreSQL backups. |
| Dev/staging | 24 hours | Best effort | 7-14 day PostgreSQL backups; no warm DR replica by default. |

### Failover flow

```mermaid
flowchart LR
  Detect[Detect regional outage] --> Freeze[Freeze deployments]
  Freeze --> Data[Promote data tier]
  Data --> Config[Switch app settings / endpoints]
  Config --> Traffic[Move Front Door origin to paired region]
  Traffic --> Verify[Run smoke and synthetic checks]
  Verify --> Resume[Resume claims ingestion]
```

### Cosmos failover

1. Confirm the primary region is unhealthy in Azure Service Health and Application Insights.
2. Trigger account failover or promote the paired region:
   ```powershell
   az cosmosdb failover-priority-change --name <cosmos-account> --resource-group fsi-prod-rg --failover-policies <paired-region>=0 <primary-region>=1
   ```
3. Verify API managed identity still has Cosmos DB data-plane access.
4. Run `/health` and a read-only claims lookup.

### PostgreSQL read replica promotion

1. Stop write-heavy background processing by setting claims-function traffic to zero or disabling ingress consumers.
2. Promote the paired-region read replica:
   ```powershell
   az postgres flexible-server replica stop --name <replica-name> --resource-group fsi-prod-rg
   ```
3. Update Key Vault/application configuration for `POSTGRES_HOST` to the promoted replica FQDN.
4. Restart Container App revisions and run smoke tests.

### Restore from backup

1. Identify restore point within retention (35 days prod, 7 days dev).
2. Restore PostgreSQL to a new server:
   ```powershell
   az postgres flexible-server restore --name <restore-server> --resource-group fsi-prod-rg --source-server <source-server-id> --restore-time <UTC-time>
   ```
3. For Cosmos, use continuous backup restore in the Azure portal or `az cosmosdb restore` to a new account, then switch application settings after validation.
4. Validate record counts, claim status integrity, and payment-event idempotency before resuming traffic.

### Queue-driven claims flow

```mermaid
sequenceDiagram
  participant API
  participant SB as Service Bus
  participant CF as claims-function
  participant DB as Cosmos/Postgres
  API->>SB: enqueue claim-ingest
  SB-->>CF: KEDA scales on queue length 10
  CF->>DB: adjudicate and persist
  CF->>SB: emit claim-decisioned/payment-events
  SB-->>CF: dead letters after maxDeliveryCount=10
  SB->>SB: auto-forward DLQ to poison-messages in Standard/Premium
```

## Phase 4 rollback workflow

Use the manual rollback workflow when canary or post-deploy metrics regress:

1. Open **Actions → rollback**.
2. Select service (`api`, `frontend`, `voice-agent`, or `claims-function`).
3. Enter the known-good revision label or revision name.
4. The workflow activates the revision, routes 100% traffic, and validates health.

## Secret rotation runbook

1. Run `.github\workflows\rotate-secrets.yml` with `dry_run=true` and confirm planned resources.
2. Run with `dry_run=false` during the approved rotation window.
3. Verify Key Vault secret versions changed and Container Apps restarted.
4. Confirm `/health`, claims ingestion, MCP discovery, and voice health.
5. Attach workflow run and Key Vault version evidence to compliance records.

For emergency JWT key rotation:

```powershell
scripts\rotate-jwt-keys.ps1 -KeyVaultName fsi-prod-kv -DualIssueDays 7
```

## Tenant onboarding

```powershell
scripts\onboard-tenant.ps1 -TenantId contoso-life -ResourceGroup fsi-prod-rg -SeedFile .\seed.json
```

Validation checklist:
- Tenant Container Apps have `TENANT_ID` set.
- Tenant Storage containers are private.
- Cosmos tenant containers use partition key `/tenantId`.
- Tenant Key Vault references resolve successfully.

## Tenant offboarding

1. Confirm legal hold and retention requirements.
2. Export tenant data and upload evidence:
   ```powershell
   scripts\offboard-tenant.ps1 -TenantId contoso-life -ResourceGroup fsi-prod-rg -ConfirmPurge
   ```
3. Confirm tenant Container Apps and Cosmos containers are removed.
4. Retain export and purge evidence according to GDPR and contractual retention.

## Error budget review

```powershell
scripts\error-budget.ps1 -AppInsightsAppId <app-id> -ApiKey <api-key>
```

Pause non-emergency production changes when the monthly error budget is exhausted unless leadership approves an exception.

## GA release

1. Confirm launch-readiness workflow produced a signed-off JSON report.
2. Create annotated tag `v2.0.0`; `release-v2.yml` builds images, publishes SBOM/provenance, signs images/checksums, creates the GitHub Release, annotates App Insights, and files release-note TODO issues.
3. Run `deploy-prod.yml` with the GA image tag and watch the 1/10/50/100 canary gates.

## Blue/green canary gates

`deploy-prod.yml` holds each stage for 10 minutes and calls `scripts\canary-gate.ps1`. Any error rate above 0.5% or p95 latency above 500 ms fails the job and automatically routes 100% traffic to the previous revision.

## Tenant lifecycle automation

Use `tenant-onboard.yml` for new tenants, `tenant-offboard.yml` only after legal approval and grace period, and `tenant-audit.yml` weekly to find unusual usage or abuse patterns.

## DR drills

`dr-drill.yml` runs monthly against a non-production resource group. Attach the workflow artifact to `certifications\audit_evidence\soc2` and file issues for RTO/RPO misses.

## Certifications

Maintain SOC 2 Type II, ISO 27001:2022, HIPAA BAA, PCI DSS SAQ-D, and GDPR DPA evidence under `infra\certifications\audit_evidence`. Generate sanitized bundles with `scripts\generate-audit-bundle.ps1`.
