# Compliance attestations

## Control mapping

| Control | Azure Policy / automation | Evidence source |
|---|---|---|
| Container Apps use managed identity | Custom policy: `containerapps-managed-identity.json`; Bicep UAMI assignment | `az policy state summarize`, Bicep deployments |
| No public IPs in prod resource group | Custom policy: `no-public-ip-prod.json`; private endpoints enabled in prod params | Policy compliance, network inventory |
| Key Vault soft-delete/purge protection | Built-in/custom Key Vault policies; `keyvault.bicep` | Prod readiness script, policy state |
| Least-privilege access | Managed identity role assignments | RBAC export |
| Logging and monitoring | Diagnostic settings in data modules and audit logs | Log Analytics, App Insights workbooks |
| Change management | GitHub Actions build/deploy gates, change freeze variable | Workflow run history |
| Vulnerability management | Trivy, pip-audit, npm audit, SBOM, signing | Build artifacts and release attestations |
| Backup and DR | Backup module, geo-replication module, runbook drills | Restore drill records, `prod-readiness-check.ps1` |
| Tenant isolation | `tenants.bicep`, per-tenant storage/Cosmos containers, `TENANT_ID` env | Onboarding logs and tenant resource tags |
| Secret rotation | Monthly rotation workflow and JWT key script | Key Vault secret versions, workflow runs |

## Quarterly evidence bundle
Run:

```powershell
scripts\compliance-report.ps1 -ResourceGroup fsi-prod-rg -WorkspaceName fsi-prod-law -KeyVaultName fsi-prod-kv -OutputPath compliance-quarterly.md
```

If `pandoc` is installed, the script can also produce a PDF using `-Pdf`.
