# GA launch plan

| Milestone | Activities | Go/no-go criteria |
|---|---|---|
| T-30 | Freeze scope, complete certification evidence plan, confirm support rota, start customer comms draft. | No P0/P1 launch blockers. |
| T-14 | Run load, security, Bicep, chaos smoke, and DR drill; finalize migration plan. | SLOs met and rollback rehearsed. |
| T-7 | Release candidate tag, tenant pilot validation, cost forecast review. | Pilot tenants pass smoke tests. |
| T-1 | Change freeze, backup verification, App Insights dashboards staffed. | Leadership and on-call sign-off. |
| T-0 | Tag `v2.0.0`, run release-v2, deploy-prod canary, monitor gates. | Error rate <0.5%, p95 <500 ms. |
| T+30 | Post-launch review, cost optimization, certification audit kickoff. | No unresolved SEV1/SEV2 launch incidents. |

Rollback criteria: canary gate breach, data-integrity regression, failed tenant provisioning, security incident, or sustained SLO burn above error budget policy.
