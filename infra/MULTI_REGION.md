# Multi-region architecture and failover

Production supports East US 2 and West Europe regional stamps behind Azure Front Door. `modules\multi_region.bicep` can run active-active (latency routing, equal priority) or active-passive (secondary lower priority) using health probes on `/health`.

## Failover procedure

1. Declare incident and freeze deployments.
2. Confirm primary-region health from Azure Service Health and App Insights.
3. Promote data services: Cosmos failover priority, PostgreSQL replica promotion, Storage RA-GRS read endpoint if needed.
4. Set Front Door secondary origin priority to `1` or disable the unhealthy primary origin.
5. Run smoke tests for `/health`, claims read, claims submit, voice health, and frontend login.
6. Keep primary disabled until post-incident data reconciliation is complete.

## Failback

Recreate replicas from the healthy region, validate replication lag, run read-only smoke tests, then gradually restore Front Door weights during a low-traffic window.
