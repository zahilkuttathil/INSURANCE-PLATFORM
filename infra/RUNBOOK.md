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
