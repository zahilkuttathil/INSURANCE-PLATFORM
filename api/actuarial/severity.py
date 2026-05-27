"""Claims severity Monte Carlo projections."""
from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np

from api.actuarial.cosmos_analytical import CosmosAnalyticalStore


@dataclass(slots=True)
class SeverityResult:
    claim_count: int
    simulation_runs: int
    confidence_level: float
    mean: float
    p50: float
    p75: float
    p95: float
    p99: float
    risk_category: str

    def model_dump(self) -> dict:
        return asdict(self)


class SeverityProjection:
    def __init__(self, store: CosmosAnalyticalStore | None = None) -> None:
        self.store = store or CosmosAnalyticalStore()

    async def run(self, claim_ids: list[str], simulation_runs: int = 10000, confidence_level: float = 0.95) -> SeverityResult:
        historical = np.array(await self.store.get_claim_severities(claim_ids), dtype=float)
        rng = np.random.default_rng(12345)
        claim_count = max(1, len(claim_ids))
        draws = rng.choice(historical, size=(simulation_runs, claim_count), replace=True).sum(axis=1)
        mean = float(np.mean(draws))
        p95 = float(np.percentile(draws, 95))
        hist_mean = float(np.mean(historical) * claim_count)
        ratio = p95 / hist_mean if hist_mean else 0
        category = "high" if ratio > 1.5 else "medium" if ratio > 1.2 else "low"
        return SeverityResult(claim_count, simulation_runs, confidence_level, mean, float(np.percentile(draws, 50)), float(np.percentile(draws, 75)), p95, float(np.percentile(draws, 99)), category)
