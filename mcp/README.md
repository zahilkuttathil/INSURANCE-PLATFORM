# MCP Server — Insurance Domain FSI Platform

All routes except `/mcp/health` are protected by `@agent_only`. Tools use in-process domain imports, not HTTP.

## Tools

- `claims/analyze` — run `RulesEngine` and return decision plus rule citations.
- `claims/payment` — calculate deductible, coinsurance, OOP max, and create a payment UUID.
- `sandbox/projection` — Monte Carlo severity/IBNR/stress projection.
- `policies/search`, `glossary/search` — TF-IDF-ish keyword search.
- `claims/list`, `policies/list`, `applications/list` — fixture-backed filters and pagination.
- `claims/extract` — structured extraction from document text (mocked for Phase 2).
- `claims/explain` — natural-language decision explanation.
- `claims/fraud_score` — fraud indicators and 0–1 score.

## Example

```powershell
curl -H "X-Agent-ID: dev" -H "X-Agent-Type: copilot" -H "Content-Type: application/json" `
  -d '{"resource":"claims","tool":"analyze","arguments":{"claim_id":"MP-0001","domain":"medical_professional"}}' `
  http://localhost:8000/mcp/call
```

## Validate

```powershell
pytest mcp/tests -q
python -m compileall mcp
```
