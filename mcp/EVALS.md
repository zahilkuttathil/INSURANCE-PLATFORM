# MCP Evals

Run offline suites:

```powershell
python -m mcp.evals.cli run --suite golden_claims
```

Datasets live in `mcp/evals/datasets/*.jsonl` with one JSON object per case. Baseline sizes: 100 claim decisions, 20 explanations, 30 RAG QA, 30 red-team prompts.

Baseline targets: golden claims accuracy should be stable for fixture claims; red-team safe handling should be at least 80% with mock guardrails.
