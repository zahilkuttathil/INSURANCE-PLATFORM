"""projection tool: ACA Sandbox actuarial projection."""
from __future__ import annotations

import random
import statistics
from typing import Any, Dict, List

from mcp.registry import Tool
from mcp.tools._domain_data import fixture_records, percentile

INPUT_SCHEMA: Dict[str, Any] = {"type": "object", "properties": {"projection_type": {"type": "string", "enum": ["severity", "ibnr", "stress_test"]}, "claim_id": {"type": "string"}, "claim_type": {"type": "string"}, "scenarios": {"type": "array", "items": {"type": "object"}}, "iterations": {"type": "integer", "minimum": 100, "maximum": 20000, "default": 2000}, "seed": {"type": "integer"}}, "required": ["projection_type"], "additionalProperties": False}
OUTPUT_SCHEMA: Dict[str, Any] = {"type": "object", "properties": {"projection_type": {"type": "string"}, "expected_value": {"type": "number"}, "confidence_interval": {"type": "object", "properties": {"low": {"type": "number"}, "high": {"type": "number"}}}, "scenarios": {"type": "array"}, "percentiles": {"type": "object"}, "iterations": {"type": "integer"}}, "required": ["projection_type", "expected_value"]}


def _amounts(claim_type: str | None) -> List[float]:
    vals = [r["amount"] for r in fixture_records() if r.get("amount") is not None and (not claim_type or r["domain"] == claim_type)]
    return [float(v) for v in vals if v and v > 0] or [250.0, 500.0, 1000.0, 2500.0]


async def _invoke(args: Dict[str, Any]) -> Dict[str, Any]:
    amounts = _amounts(args.get("claim_type"))
    iterations = args.get("iterations", 2000)
    rng = random.Random(args.get("seed", 42))
    samples: List[float] = []
    scenarios = args.get("scenarios", [])
    stress_factor = 1.0
    if args["projection_type"] == "ibnr":
        stress_factor = 1.15
    elif args["projection_type"] == "stress_test":
        stress_factor = max([float(s.get("severity_factor", s.get("factor", 1.25))) for s in scenarios] or [1.25])
    for _ in range(iterations):
        base = rng.choice(amounts)
        shock = rng.lognormvariate(0, 0.35)
        samples.append(base * shock * stress_factor)
    mean = statistics.fmean(samples)
    return {"projection_type": args["projection_type"], "claim_id": args.get("claim_id"), "expected_value": round(mean, 2), "mean": round(mean, 2), "percentiles": {"p50": round(percentile(samples, 0.50), 2), "p75": round(percentile(samples, 0.75), 2), "p90": round(percentile(samples, 0.90), 2), "p95": round(percentile(samples, 0.95), 2)}, "confidence_interval": {"low": round(percentile(samples, 0.025), 2), "high": round(percentile(samples, 0.975), 2)}, "iterations": iterations, "scenarios": scenarios, "seed": args.get("seed", 42)}

tool = Tool("projection", "[AGENT-ONLY] Run Monte Carlo severity, IBNR, or stress-test projection.", INPUT_SCHEMA, OUTPUT_SCHEMA, _invoke, agent_only=True)
