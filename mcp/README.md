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

## Phase 4 quality, guardrails, evals, A/B, and cost

- Guardrails (`mcp.guardrails`) protect all LLM-calling tools: content safety, PII redaction, prompt-injection detection, output cleanup, and citation validation.
- Evals (`mcp.evals`) include golden claims, explanations, RAG QA, and red-team JSONL suites. Run with `python -m mcp.evals.cli run --suite golden_claims`.
- Experiments (`mcp.experiments`) provide sticky A/B model bucketing for claim analysis.
- Cost tracking (`mcp.cost`) logs token usage to `mcp/cost/usage_log.jsonl` and exposes admin summaries.

See `GUARDRAILS.md`, `EVALS.md`, and `COST.md`.

## Phase 5 deployment and launch

- Marketplace endpoints: `GET /mcp/agents` and `POST /mcp/agents/{id}/invoke`.
- RAG hardening includes versioned index rollback, background reindex progress, health checks, and retrieval drift monitoring.
- Model lifecycle modules track deployments, shadow candidate models, canary rollout gates, and one-command rollback.
- Analytics and compliance modules provide conversation summaries, explainability records, human-review routing, and bias audits.
- See `RUNBOOK.md` and `LAUNCH_NOTES_v2.0.md`.

## Phase 3 RAG, LLM, and observability

- `mcp.rag` chunks reference/fixture documents, embeds with Azure OpenAI `text-embedding-3-small`, and falls back to deterministic hash embeddings when Azure config is absent.
- `search`, `qa`, and `chat` use `RAGRetriever`; results keep `id`, `score`, `snippet`, and add `metadata.source_doc`, `metadata.chunk_index`, and `metadata.embedding_model`.
- `LLM_PROVIDER=azure_openai|mock` selects the provider. Default `mock` is deterministic for tests; Azure uses `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_KEY`, and deployment env vars.
- Tool calls are wrapped in OpenTelemetry-compatible spans. Without `OTEL_EXPORTER_OTLP_ENDPOINT`, tracing is no-op while structured Application Insights-friendly JSON logs are still emitted.
- Rebuild the local index with `python -m mcp.rag.cli reindex`.
