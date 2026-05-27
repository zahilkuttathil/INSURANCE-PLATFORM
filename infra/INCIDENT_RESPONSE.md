# Incident Response

## Severity matrix

| Severity | Definition | Page | Customer comms | Target |
|---|---|---|---|---|
| Sev0 | Full outage, confirmed breach, or regulatory reporting trigger | Immediate primary + secondary + leadership | 30 min | Mitigate < 1h |
| Sev1 | Major claims/payment/API degradation, no broad workaround | Immediate primary + secondary | 60 min | Mitigate < 1h |
| Sev2 | Partial degradation, tenant-specific major impact, workaround exists | Business-hours or on-call based on impact | As needed | Mitigate < 4h |
| Sev3 | Minor bug, operational warning, no material customer impact | Ticket | No | Next sprint |

## Paging flow
1. Alert fires to action group (PagerDuty, Teams, email).
2. Primary acknowledges within 5 minutes; secondary is auto-escalated otherwise.
3. Incident commander opens `#incident-YYYYMMDD-short-name`.
4. Scribe records timeline, customer impact, decisions, and evidence links.
5. Commander declares mitigation, recovery, and close.

## Communication templates

### Initial customer update
We are investigating an issue affecting `<capability>`. Current impact: `<impact>`. Next update in `<time>`.

### Mitigation update
We have mitigated the issue affecting `<capability>` and are monitoring recovery. Root cause analysis will follow.

## Blameless postmortem template
- Incident ID / Severity / Dates
- Customer and tenant impact
- Detection source
- Timeline
- Root cause
- What went well
- What went poorly
- Corrective actions with owners and due dates
- Evidence links (alerts, deployments, traces, policy/compliance artifacts)

## GA paging and communications addendum

- Paging tree: primary on-call → secondary on-call → engineering manager → incident commander → executive sponsor.
- SEV1: customer data loss, platform unavailable, active security incident. Page immediately; 15-minute updates.
- SEV2: major tenant impact or SLO breach. Page business-hours plus on-call; 30-minute updates.
- SEV3: degraded feature or isolated tenant impact. Triage in next support window.
- SEV4: cosmetic/docs/non-urgent follow-up.

Template: "We are investigating an issue affecting <scope>. Impact started at <UTC>. Next update by <UTC>." Rollback when canary gates fail, data integrity is uncertain, or error-budget burn exceeds policy.
