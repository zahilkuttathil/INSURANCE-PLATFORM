# Production SLOs and Error Budgets

| SLO | Target | Measurement | Alert |
|---|---:|---|---|
| API availability | 99.9% monthly | Successful `requests` / total `requests` for API role | Page at projected 100% monthly burn |
| API latency | p95 < 500 ms | App Insights request duration | Page when 15-min p95 > 500 ms |
| Time to acknowledge | 5 minutes | PagerDuty/incident channel timestamps | Escalate at 5 minutes |
| MTTR | 1 hour | Incident open-to-mitigated time | Leadership escalation at 45 minutes |
| Claims ingestion lag | p95 < 5 minutes | Service Bus and processing telemetry | Page at > 5 minutes |
| Voice setup latency | p95 < 1.5 seconds | Voice-agent custom metrics | Warn at > 1.5 seconds |

Monthly API availability error budget for 99.9% is about 43.2 minutes. Burn is reviewed weekly and before production releases.
