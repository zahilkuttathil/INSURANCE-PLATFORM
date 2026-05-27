# Insurance Domain FSI Platform v2.0 Release Notes

Phase 5 completes the production launch backend. Highlights: versioned `/api/v1` compatibility aliases, tenant administration, tenant-scoped data access, portal API keys, quota/usage reporting, async jobs, bulk operations, richer `/api/metrics`, and executable launch sign-off tests. Existing `/api/*` routes remain the latest-version alias.

Operational readiness includes JWT issuer/audience enforcement, agent-only sensitive writes, audit logging, rate limiting, health probes, OpenAPI summaries, and migration tooling for legacy CSV/JSON claim extracts.
