# Insurance FSI Platform — FastAPI Backend

Phase 3 extends the Core Backend for Insurance Domain FSI Platform v2.0 with advanced storage, actuarial, caching, performance, and eventing features.

## What's in this directory

| Path | Purpose |
|------|---------|
| `main.py` | FastAPI app factory, middleware, router mount points, rule registration |
| `database/` | Async SQLAlchemy engine, Alembic migration, seed script/data |
| `models/` | 12 ORM models with UUID PKs and portable JSON/GUID types |
| `schemas/` | Pydantic v2 request/response models |
| `routes/` | Claims, policies, underwriting, mortgage, payments, reference data, health |
| `orchestrator/` | 8-step claim intake/adjudication pipeline and lock strategies |
| `storage/` | Azure Blob async adapter plus local filesystem emulator |
| `actuarial/` | ACA Sandbox analytical-store adapters and projection calculators |
| `cache/` | In-memory/Redis cache backend and route decorator |
| `perf/` | Timing middleware and on-demand profiler endpoint |
| `events/` | Service Bus publisher and tenant webhook subscriptions |
| `services/rules_runner.py` | Adapter over `domain.rules.engine.RulesEngine` |
| `security/` | JWT verification and hardened `@agent_only` decorator |
| `tests/` | Phase 2 endpoint, auth, orchestrator, and rules tests |

## Endpoint coverage

The app exposes 88 OpenAPI operations across claims, policies, underwriting,
mortgage underwriting, payments, reference data, actuarial analytics, webhooks,
performance/admin, and system health.

## Claims orchestrator

`ClaimOrchestrator.process()` performs: dedup hash, lock acquisition via
`InMemoryLock`, `PostgresAdvisoryLock`, or optional `RedisLock`, submission-type
detection, document text pass-through, keyword domain classification,
claim/document persistence, confidence routing, rules execution, and payment
creation for approved decisions. See `api/ARCHITECTURE.md`.

## Database setup and seed

```powershell
alembic -c api/alembic.ini upgrade head
python -m api.database.seed
```

The seed script creates 10 customers, 20 policies, 50 claims, sample reference
codes, and active business-rule rows.

## Local development

```powershell
python -m venv .venv-p3-be
.\.venv-p3-be\Scripts\Activate.ps1
pip install -r api\requirements.txt -r api\requirements-dev.txt jsonschema httpx
uvicorn api.main:app --reload --port 8000
```

## Running tests

```powershell
pytest api\tests tests\integration -q
python -m compileall api
```

Tests run against SQLite in-memory with deterministic JWT settings from
`api/tests/conftest.py`; blob tests use `data/blob_emulator` unless
`AZURE_STORAGE_CONNECTION_STRING` is set.

## Phase 3 advanced features

### Blob upload flow

`POST /api/claims/{claim_id}/documents` accepts either legacy JSON registration
or `multipart/form-data` with a `file` part. Uploaded bytes are stored through
`api.storage.get_blob_client()`, which chooses Azure Blob Storage when Azure
storage env vars are present and otherwise uses the local filesystem emulator.
The `claim_documents` row stores `blob_path`, `content_type`, `sha256`, and
`size_bytes`. Browser direct upload uses `POST /api/claims/{claim_id}/documents/presign`
for a write SAS; download uses `GET /api/claims/{claim_id}/documents/{document_id}/download`
for a read SAS or redirect.

### Advisory locks

The orchestrator uses `api.orchestrator.locks.get_lock_strategy()`: Redis when
`REDIS_URL` is configured, PostgreSQL advisory locks for PostgreSQL sessions,
and an in-memory lock for tests/SQLite.

### Actuarial endpoints

All `/api/actuarial/*` write/compute endpoints are `@agent_only`: severity
Monte Carlo, IBNR chain ladder, stress testing, and cached historical triangles.
The Cosmos analytical adapter returns deterministic ACA Sandbox mock data when
Cosmos analytical endpoints are not configured.

### Caching strategy

Reference data endpoints cache for one hour, policy coverage caches for ten
minutes, and historical triangles cache for one hour. Responses include
`X-Cache: MISS` or `X-Cache: HIT`.

### Load testing

```powershell
locust -f tests/load/locustfile.py --host http://localhost:8000 --users 100 --spawn-rate 10 -t 5m
```

### Webhooks and events

`POST /api/webhooks` registers tenant subscriptions. Domain events
(`ClaimCreated`, `ClaimAdjudicated`, `ClaimApproved`, `PaymentInitiated`,
`PaymentSettled`) publish to Service Bus when configured and always dispatch
webhook POSTs signed with `X-Insurance-Signature-256: sha256=<hmac>`.

## Authentication

Agent-only write operations use verified JWTs with issuer/audience checks. Claims
approve/deny require `claims:write`; payment create/confirm/reverse require
`payment:initiate`. `/api/whoami` returns the authenticated agent identity.

## Phase 4 Quality & Demo Operations

- Security headers are applied globally: HSTS, content-type nosniff, frame deny, referrer, permissions, and CSP. Route-specific overrides can be registered on `app.state.security_header_overrides`.
- Rate limits use token buckets by IP + agent: 100 req/min default, 10 req/min auth paths, 1000 req/min read paths. Set per-route overrides on `app.state.rate_limit_overrides`; Redis can be introduced behind the same backend contract when `REDIS_URL` is configured.
- Cookie-auth write flows require `GET /api/security/csrf-token` and the returned token in `X-CSRF-Token`.
- Audit events for write operations are stored in `audit_logs`; search with `GET /api/audit/search` using an agent token with `audit:read`.
- Deep readiness: `GET /health/deep`; startup gate: `GET /health/startup`.
- Demo data: `python -m api.database.seed_demo --reset`.


## Phase 5 Deployment & Launch

- Versioning: `/api/*` remains latest and `/api/v1/*` is a backwards-compatible alias with OpenAPI v1 path entries.
- Tenant management: `/api/admin/tenants` supports onboarding, updates, usage detail, suspension, and GDPR grace-period offboarding. Claims, policies, payments, and audit logs carry `tenant_id`.
- Portal: `/api/portal/keys`, `/api/portal/usage`, plan quotas, and `/api/portal/openapi.json` support customer integrations.
- Bulk and async jobs: `/api/claims/bulk`, agent-only `/api/payments/bulk`, `/api/admin/bulk-export`, and `/api/admin/jobs/{id}`.
- Migration tooling: `python -m api.migrations.runner --source legacy.csv --dry-run` validates legacy CSV/JSON extracts.
- Launch validation: `pytest tests\launch -q`; full validation: `python -m compileall api` then `pytest api\tests tests\integration tests\security tests\perf tests\launch -q`.
