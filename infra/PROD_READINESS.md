# Production Readiness Checklist

This 80-point checklist maps launch readiness to SLA targets, runbooks, monitoring, alerting, rotation, backup/DR, dependency patching, incidents, on-call, and postmortems. Status values: `Ready`, `Needs evidence`, `Blocked`, `N/A`.

## SLA targets
1. API availability SLO is 99.9% monthly and documented in `infra/SLOs.md`.
2. API p95 latency SLO is below 500 ms for steady-state production traffic.
3. Voice WebSocket setup p95 is below 1,500 ms and reconnects are tracked.
4. Claims ingestion queue lag target is below 5 minutes at p95.
5. MCP discovery p95 target is below 700 ms.
6. Synthetic checks cover API `/health`, frontend root, and critical claim flows.
7. Error budget burn alerts fire before 50%, 75%, and 100% monthly burn.
8. SLO dashboard/workbook is imported and shared with operations.

## Runbook coverage
9. Rollback runbook includes manual and workflow rollback paths.
10. Secret rotation runbook covers Postgres, Cosmos, SAS signing, and JWT keys.
11. Tenant onboarding runbook includes provision, seed, registration, and verification.
12. Tenant offboarding runbook includes export, legal hold check, purge, and evidence.
13. DR runbook covers Cosmos failover and PostgreSQL replica promotion.
14. Backup restore runbook includes PostgreSQL point-in-time restore validation.
15. Load testing runbook includes baseline comparison and release gate handling.
16. Change-freeze override process is documented and approval-based.

## Monitoring
17. Application Insights is workspace-based and connected to Log Analytics.
18. Container Apps console/system logs are retained in Log Analytics.
19. PostgreSQL diagnostic logs and metrics are enabled.
20. Cosmos data-plane/control-plane diagnostics are enabled.
21. Storage blob/queue diagnostics are enabled.
22. Front Door/WAF diagnostics are enabled when Front Door is deployed.
23. Workbooks exist for API, voice, MCP, fraud, and SLA views.
24. Deployment annotations are emitted to App Insights for correlation.

## Alerting
25. Action group has at least one email receiver.
26. PagerDuty receiver is configured for production severity 0-2 alerts.
27. Teams receiver is configured for operational visibility.
28. High API error rate alert is enabled.
29. API availability SLO alert is enabled.
30. API p95 latency SLO alert is enabled.
31. Key Vault denied alert is enabled.
32. Database connection failure alert is enabled.
33. ACR push failure alert is enabled.
34. Voice WebSocket error alert is enabled.
35. Fraud detection pipeline alert is enabled.
36. Alert routing is tested quarterly.

## Secrets rotation
37. Key Vault soft-delete is enabled.
38. Key Vault purge protection is enabled in production.
39. Postgres admin password is rotated monthly or after personnel changes.
40. Cosmos keys are regenerated monthly with dual-key overlap.
41. SAS token signing key is rolled monthly.
42. JWT RS256 keys use JWKS publishing and dual-issuing windows.
43. Container Apps are restarted after Key Vault reference changes.
44. Rotation evidence is retained for quarterly compliance.

## Backup verification
45. PostgreSQL retention is 35 days in production.
46. PostgreSQL geo-redundant backup is enabled in production.
47. Latest successful PostgreSQL backup is less than 24 hours old.
48. Cosmos continuous backup is enabled in production.
49. Storage account uses RA-GRS in production.
50. Backup restore drill is completed quarterly.
51. Tenant export containers are private and tagged for GDPR evidence.
52. Offboarding purge evidence is immutable or separately retained.

## DR drill cadence
53. Regional failover tabletop is performed quarterly.
54. Cosmos failover drill is performed at least twice per year.
55. PostgreSQL replica promotion drill is performed at least twice per year.
56. Front Door origin failover is tested quarterly when Front Door is enabled.
57. DR RPO is validated against telemetry after every drill.
58. DR RTO is measured end-to-end and tracked against 1 hour.
59. Queue backlog replay is validated after DR simulation.
60. DR contact list is reviewed monthly.

## Dependency patching SLA
61. Critical dependency patches are applied within 48 hours.
62. High dependency patches are applied within 7 days.
63. Medium dependency patches are applied within 30 days.
64. Dependabot/dependency-update workflow is enabled.
65. Base container images are rebuilt at least monthly.
66. Trivy fails builds on HIGH and CRITICAL findings.
67. SBOM artifacts are retained for releases.
68. Signed provenance/attestations are available for production images.

## Incident severity matrix
69. Sev0 means complete production outage or confirmed data breach.
70. Sev1 means major user-facing degradation or payment/claims halt.
71. Sev2 means partial degradation with workaround.
72. Sev3 means minor degradation, non-urgent bug, or isolated tenant impact.
73. Severity to paging policy is defined in `infra/INCIDENT_RESPONSE.md`.
74. Customer communications templates are ready for Sev0/Sev1.

## On-call rotation
75. Primary and secondary on-call are defined for each week.
76. Escalation path includes Cloud, App, Security, and Leadership contacts.
77. PagerDuty schedule has no gaps for production hours.
78. Teams incident channel naming convention is documented.

## Postmortem template
79. Blameless postmortem template includes timeline, impact, root cause, and action items.
80. Corrective actions have owners, due dates, and verification evidence.
