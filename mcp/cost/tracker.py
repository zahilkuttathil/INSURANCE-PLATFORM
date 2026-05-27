"""Per-request token accounting and cost summaries."""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable

from mcp.observability.tracing import get_tracer

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_LOG = ROOT / "mcp" / "cost" / "usage_log.jsonl"
PRICING = ROOT / "mcp" / "cost" / "pricing.yaml"


@dataclass(frozen=True)
class UsageRecord:
    timestamp: str
    agent_id: str
    tool_name: str
    model: str
    input_tokens: int
    output_tokens: int
    cost_usd: float


class CostTracker:
    def __init__(self, log_path: Path | None = None, pricing_path: Path | None = None) -> None:
        self.log_path = log_path or DEFAULT_LOG
        self.pricing_path = pricing_path or PRICING
        self.log_path.parent.mkdir(parents=True, exist_ok=True)

    def estimate(self, model: str, input_tokens: int, output_tokens: int) -> float:
        pricing = self._pricing()
        rates = pricing.get(model) or pricing.get(model.lower()) or pricing.get("mock", {"input_per_1k": 0.0, "output_per_1k": 0.0})
        return round((input_tokens / 1000.0) * rates.get("input_per_1k", 0.0) + (output_tokens / 1000.0) * rates.get("output_per_1k", 0.0), 8)

    def record(self, *, agent_id: str, tool_name: str, model: str, input_tokens: int, output_tokens: int) -> UsageRecord:
        record = UsageRecord(
            timestamp=datetime.now(timezone.utc).isoformat(), agent_id=agent_id, tool_name=tool_name,
            model=model, input_tokens=input_tokens, output_tokens=output_tokens,
            cost_usd=self.estimate(model, input_tokens, output_tokens),
        )
        with self.log_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(asdict(record), sort_keys=True) + "\n")
        with get_tracer().span("mcp.cost.record", {"agent_id": agent_id, "tool": tool_name, "model": model, "cost_usd": record.cost_usd}):
            pass
        return record

    def summary(self, *, from_ts: str | None = None, to_ts: str | None = None, agent_id: str | None = None) -> Dict[str, Any]:
        rows = list(self._read_records())
        if from_ts:
            rows = [r for r in rows if r["timestamp"] >= from_ts]
        if to_ts:
            rows = [r for r in rows if r["timestamp"] <= to_ts]
        if agent_id:
            rows = [r for r in rows if r.get("agent_id") == agent_id]
        by_model: Dict[str, Dict[str, Any]] = {}
        by_tool: Dict[str, Dict[str, Any]] = {}
        for row in rows:
            for bucket, key in [(by_model, row.get("model", "unknown")), (by_tool, row.get("tool_name", "unknown"))]:
                item = bucket.setdefault(key, {"requests": 0, "input_tokens": 0, "output_tokens": 0, "cost_usd": 0.0})
                item["requests"] += 1
                item["input_tokens"] += int(row.get("input_tokens", 0))
                item["output_tokens"] += int(row.get("output_tokens", 0))
                item["cost_usd"] = round(item["cost_usd"] + float(row.get("cost_usd", 0.0)), 8)
        return {
            "requests": len(rows),
            "input_tokens": sum(int(r.get("input_tokens", 0)) for r in rows),
            "output_tokens": sum(int(r.get("output_tokens", 0)) for r in rows),
            "cost_usd": round(sum(float(r.get("cost_usd", 0.0)) for r in rows), 8),
            "by_model": by_model,
            "by_tool": by_tool,
        }

    def _read_records(self) -> Iterable[Dict[str, Any]]:
        if not self.log_path.exists():
            return []
        out = []
        for line in self.log_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                try:
                    out.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
        return out

    def _pricing(self) -> Dict[str, Dict[str, float]]:
        if not self.pricing_path.exists():
            return {"mock": {"input_per_1k": 0.0, "output_per_1k": 0.0}}
        try:
            import yaml  # type: ignore
            data = yaml.safe_load(self.pricing_path.read_text(encoding="utf-8")) or {}
            return {str(k): {str(rk): float(rv) for rk, rv in (v or {}).items()} for k, v in data.items()}
        except Exception:
            data: Dict[str, Dict[str, float]] = {}
            current = None
            for raw in self.pricing_path.read_text(encoding="utf-8").splitlines():
                line = raw.split("#", 1)[0].rstrip()
                if not line:
                    continue
                if not line.startswith(" ") and line.endswith(":"):
                    current = line[:-1]
                    data[current] = {}
                elif current and ":" in line:
                    k, v = line.strip().split(":", 1)
                    data[current][k.strip()] = float(v.strip())
            return data
