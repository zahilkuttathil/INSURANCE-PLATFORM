# API Runbook

## Replay/export audit
Use `GET /api/audit/search` with an agent token (`audit:read`) or call `api.audit.exporters.export_jsonl` from an ops script.

## Run data quality
`POST /api/admin/data-quality/run` with `admin` scope reports orphan line items, negative amounts, future claims, and decisions without rule executions.

## Profile slow endpoint
Use existing `/admin/profile` plus Phase 4 N+1 logs from `api.perf.query_optimizer`. Tune `DB_POOL_SIZE`, `DB_MAX_OVERFLOW`, and `DB_POOL_RECYCLE` for production.

## Demo seed
`python -m api.database.seed_demo --reset` creates 100 customers, 200 policies, 500 claims, 20 underwriting apps, 30 mortgages, 50 payments, and audit history.
