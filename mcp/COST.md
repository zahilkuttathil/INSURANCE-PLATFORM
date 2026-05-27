# MCP Cost Tracking

`mcp.cost.CostTracker` records each guarded LLM request to `mcp/cost/usage_log.jsonl` and estimates USD using `mcp/cost/pricing.yaml`.

Admin summary endpoint:

```http
GET /mcp/cost/summary?from=&to=&agent_id=
```

Pricing is per 1K input/output tokens and can be adjusted without code changes.
