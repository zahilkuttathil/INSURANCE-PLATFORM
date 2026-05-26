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

Use App Insights request rate and Container Apps replica metrics to justify changes. Keep function min replicas at 0 unless event latency requires warm workers.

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
