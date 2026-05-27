# Compliance checklist

| Control area | SOC 2 | ISO 27001 | Platform evidence |
|---|---|---|---|
| Access control | CC6.1, CC6.2 | A.5.15, A.5.16 | Per-service managed identities, least-privilege RBAC, OIDC deployments, Key Vault references. |
| Change management | CC8.1 | A.8.32 | Build quality gate, Bicep validation, PSRule, environment approvals, release tags. |
| Logging and monitoring | CC7.2, CC7.3 | A.8.15, A.8.16 | Log Analytics, Application Insights, subscription audit logs retained 365 days for security events. |
| Availability | CC7.1 | A.5.30, A.8.14 | KEDA autoscale, Container Apps zone redundancy in prod, DR replicas, backup retention. |
| Incident response | CC7.4, CC7.5 | A.5.24-A.5.28 | Runbook rollback, DR failover, chaos scenarios, alert-driven triage. |
| Data protection | CC6.7 | A.8.24 | TLS 1.2+, private endpoints for prod, storage RAGRS, Cosmos/Postgres backup policy. |
| Vendor/cloud governance | CC9.2 | A.5.19, A.5.23 | Azure Policy audit assignments for storage networking, Key Vault soft-delete, identity, CMK posture. |
| Cost governance | CC3.2 | A.5.31 | Monthly Azure Budgets by environment and consumption export script. |

## Evidence collection

- Export policy compliance: `az policy state summarize`
- Export audit logs: Log Analytics `AzureActivity | where CategoryValue in ('Security','Policy')`
- Export costs: `scripts\cost-report.ps1 -OutputPath cost-report.csv`
- Release evidence: tag-triggered `release.yml` run and GitHub Release changelog.
