# Cost optimization

## Reserved capacity

- Use 1-year reserved capacity for steady PostgreSQL Flexible Server prod compute after 30 days of utilization data.
- Evaluate Azure Savings Plan for Container Apps baseline CPU once GA traffic stabilizes.
- Reserve Log Analytics commitment tier only after ingestion remains above the next tier for two billing cycles.

## Autoscaling tuning

- API: maintain min 2 in prod; tune HTTP concurrency target from 50 to 75 if p95 remains below 350 ms.
- Frontend: min 2 and max 10; increase only when Front Door origin latency exceeds SLO.
- Claims function: scale on Service Bus queue depth; review DLQ and processing latency before increasing max replicas.

## Storage tier strategy

- Hot tier for active uploads and claims evidence.
- Lifecycle policy moves blobs to cool after 90 days and archive after 365 days.
- Cosmos cold operational data should be TTL archived after 180 days to analytical/export storage before expiration.

Run `scripts\cost-anomaly.ps1` daily to open issues for >30% week-over-week service increases.
