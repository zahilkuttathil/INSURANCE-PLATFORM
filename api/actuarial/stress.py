"""Actuarial stress testing scenarios."""
from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(slots=True)
class StressResult:
    base_loss: float
    scenarios: list[dict]
    worst_case: dict

    def model_dump(self) -> dict:
        return asdict(self)


class StressTester:
    def run(self, scenarios: list[dict]) -> StressResult:
        base = 1_000_000.0
        results: list[dict] = []
        for scenario in scenarios or [{"name": "baseline"}]:
            inflation = float(scenario.get("inflation", scenario.get("inflation_rate", 0)))
            interest = float(scenario.get("interest_rate_shift", scenario.get("interest_shift", 0)))
            severity = float(scenario.get("severity_shift", 0))
            stressed = base * (1 + inflation + severity) / max(0.01, 1 + interest)
            results.append({"name": scenario.get("name", "scenario"), "projected_loss": stressed, "delta": stressed - base, "delta_pct": (stressed / base) - 1})
        worst = max(results, key=lambda item: item["projected_loss"])
        return StressResult(base, results, worst)
