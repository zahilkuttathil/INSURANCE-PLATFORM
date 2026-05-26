# Insurance FSI Platform — FastAPI Backend

Phase 1 scaffold for the Insurance Domain FSI Platform v2.0 backend.

## What's in this directory

| Path | Purpose |
|------|---------|
| `main.py` | FastAPI app factory, middleware wiring, router mount points |
| `config.py` | Pydantic-Settings configuration (env-driven) |
| `database/` | Async SQLAlchemy 2.0 engine, session, Alembic migrations |
| `models/` | ORM models (12 core tables with mixins for UUID PK + timestamps) |
| `schemas/` | Pydantic v2 request / response models |
| `routes/` | Routers for claims, policies, underwriting, payments, reference data, health |
| `middleware/` | Auth, structured request logging, exception handlers |
| `security/` | `JWT` issue/verify, `AgentType` enum, `@agent_only` decorator |
| `tests/` | pytest suite (health, JWT, `@agent_only`, route stubs) |

> The `api/mcp/` subdirectory belongs to the **AI / Agent squad** and is left
> untouched. `main.py` reserves the `/mcp` mount point with a `TODO` marker.

## Local development

```powershell
# 1. Create a venv (name is gitignored)
python -m venv .venv-backend
.\.venv-backend\Scripts\Activate.ps1

# 2. Install runtime + dev dependencies
pip install -r api/requirements.txt -r api/requirements-dev.txt

# 3. Configure environment (defaults to in-memory SQLite if unset)
Copy-Item api/.env.example api/.env

# 4. Apply migrations (after generating one, see below)
alembic -c api/alembic.ini upgrade head

# 5. Run the API
uvicorn api.main:app --reload --port 8000
```

Open <http://localhost:8000/docs> for Swagger UI.

## Running tests

```powershell
pytest api/tests -q
```

The test suite uses SQLite in-memory and a deterministic `JWT_SECRET`
configured in `api/tests/conftest.py`. No external services are required.

## Database migrations (Alembic)

Alembic is initialized at `api/database/migrations/` with `alembic.ini` at
`api/alembic.ini`. The environment reads `DATABASE_URL` from application
`Settings`. To generate the initial migration once you have a live database:

```powershell
alembic -c api/alembic.ini revision --autogenerate -m "initial schema"
alembic -c api/alembic.ini upgrade head
```

If you want the schema without writing a migration (e.g. for tests),
`Base.metadata.create_all(engine.sync_engine)` against the configured engine
will reflect all 12 declarative models registered through `api/models/__init__.py`.

## Authentication & agent identity

The `@agent_only` decorator (`api/security/agent_only.py`) is adapted from
`docs/MCP_AND_AGENT_SECURITY_REFERENCE.md`. It supports three identification
mechanisms in order of precedence:

1. `Authorization: Bearer <signed JWT>` — production path. Tokens are verified
   against `JWT_SECRET` / `JWT_ISSUER` / `JWT_AUDIENCE` from `config.py`.
2. `X-Agent-ID` + `X-Agent-Type` — for pre-registered agents on internal
   networks.
3. `X-MCP-Client` — MCP protocol indicator (default agent type: `copilot`).

```python
from api.security import agent_only, AgentType

@router.post("/api/claims/{claim_id}/payment")
@agent_only(
    agent_types=[AgentType.COPILOT, AgentType.FOUNDRY],
    require_scopes=["payment:initiate"],
)
async def initiate_payment(request: Request, claim_id: UUID): ...
```

A `require_agent(...)` dependency factory is also available for dependency-style
usage.

## Configuration

All settings are read from environment variables via `api/config.py`. See
`api/.env.example` for the full list. **Never** commit a real `.env`.

## Phase 1 deliverable status

- [x] FastAPI 0.115+ project scaffold
- [x] Async SQLAlchemy 2.0 + Pydantic v2
- [x] 12 ORM models (covers all model classes required by the prompt;
      ready to expand to 39+ in Phase 2)
- [x] Alembic initialized (env.py, script.py.mako, versions/)
- [x] 40+ router stubs across 6 domains (501 with structured error body)
- [x] JWT issue/verify + `@agent_only` decorator + `AgentType` enum
- [x] Structured logging + correlation ID middleware
- [x] Multi-stage Dockerfile, non-root user, port 80
- [x] pytest suite with ≥ 5 tests (see `api/tests/`)
