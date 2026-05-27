# DR drill playbook

1. Announce monthly non-production DR drill and freeze staging changes.
2. Start `.github\workflows\dr-drill.yml` or wait for scheduled run.
3. Validate secondary region deployment, Front Door health probe, data read path, queue pause/resume, and smoke tests.
4. Restore primary routing and verify the original staging endpoint.
5. Record RTO/RPO observations and attach the workflow artifact to audit evidence.
6. File follow-up issues for missed targets, manual steps, or stale runbook instructions.
