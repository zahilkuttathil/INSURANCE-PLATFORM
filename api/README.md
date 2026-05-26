# Insurance FSI Platform — FastAPI Backend

Phase 2 implements the Core Backend for Insurance Domain FSI Platform v2.0.

## What's in this directory

| Path | Purpose |
|------|---------|
| `main.py` | FastAPI app factory, middleware, router mount points, rule registration |
| `database/` | Async SQLAlchemy engine, Alembic migration, seed script/data |
| `models/` | 12 ORM models with UUID PKs and portable JSON/GUID types |
| `schemas/` | Pydantic v2 request/response models |
| `routes/` | Claims, policies, underwriting, mortgage, payments, reference data, health |
| `orchestrator/` | 8-step claim intake/adjudication pipeline |
| `services/rules_runner.py` | Adapter over `domain.rules.engine.RulesEngine` |
| `security/` | JWT verification and hardened `@agent_only` decorator |
| `tests/` | Phase 2 endpoint, auth, orchestrator, and rules tests |

## Endpoint coverage

The app exposes 55+ OpenAPI operations across claims, policies, underwriting,
mortgage underwriting, payments, reference data, and system health. All formerly
stubbed routes now return concrete non-501 responses for valid input.

## Claims orchestrator

`ClaimOrchestrator.process()` performs: dedup hash, in-process test lock,
submission-type detection, document text pass-through, keyword domain
classification, claim/document persistence, confidence routing, rules execution,
and payment creation for approved decisions. See `api/ARCHITECTURE.md`.

## Database setup and seed

```powershell
alembic -c api/alembic.ini upgrade head
python -m api.database.seed
```

The seed script creates 10 customers, 20 policies, 50 claims, sample reference
codes, and active business-rule rows.

## Local development

```powershell
python -m venv .venv-p2
.\.venv-p2\Scripts\Activate.ps1
pip install -r api\requirements.txt -r api\requirements-dev.txt jsonschema httpx
uvicorn api.main:app --reload --port 8000
```

## Running tests

```powershell
pytest api\tests tests\integration -q
python -m compileall api
```

Tests run against SQLite in-memory with deterministic JWT settings from
`api/tests/conftest.py`; no external services are required.

## Authentication

Agent-only write operations use verified JWTs with issuer/audience checks. Claims
approve/deny require `claims:write`; payment create/confirm/reverse require
`payment:initiate`. `/api/whoami` returns the authenticated agent identity.
