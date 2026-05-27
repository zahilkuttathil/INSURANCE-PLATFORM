# AI Operational Runbook

## Reindex RAG
1. Run `python -m mcp.rag.cli reindex` for a foreground rebuild.
2. For production jobs, use `ReindexJobManager.start()` and monitor `status(job_id)` until `completed`.
3. Verify health with `check_versioned_health()` and confirm size, freshness, and latency.
4. If quality drifts, call `VersionedIndexManager.rollback(<prior_version>)`.

## Switch model
1. Register the target in `mcp.llm.registry.ModelRegistry`.
2. Run evals: `python -m mcp.evals.cli run --suite golden_claims` and red-team suite.
3. Start canary with 5%, then 25%, 50%, and 100% only when eval score passes threshold.
4. Use `rollback_model()` if latency, cost, safety, or quality gates fail.

## Run eval suite
```powershell
python -m mcp.evals.cli run --suite golden_claims
python -m mcp.evals.cli run --suite red_team
pytest mcp/tests voice-agent/tests -q
```

## Escalate to humans
Route decisions to `HumanReviewQueue` when confidence is below `0.7`, fraud score exceeds `0.6`, or compliance requires manual review.
