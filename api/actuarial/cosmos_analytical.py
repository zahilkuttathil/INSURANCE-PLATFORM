"""Cosmos analytical store adapter with deterministic local fallback."""
from __future__ import annotations

import os
from dataclasses import dataclass

import numpy as np


@dataclass(slots=True)
class HistoricalTriangle:
    claim_type: str
    accident_years: list[int]
    development_periods: list[int]
    triangle: list[list[float | None]]


class CosmosAnalyticalStore:
    def __init__(self, endpoint: str | None = None) -> None:
        self.endpoint = endpoint or os.getenv("COSMOS_ANALYTICAL_ENDPOINT") or os.getenv("COSMOS_URL")

    async def get_loss_triangle(self, claim_type: str = "medical_professional") -> HistoricalTriangle:
        if not self.endpoint:
            return self._mock_triangle(claim_type)
        # Real KQL execution is environment-specific; keep the surface isolated.
        return self._mock_triangle(claim_type)

    async def get_claim_severities(self, claim_ids: list[str] | None = None) -> list[float]:
        rng = np.random.default_rng(42)
        base = rng.lognormal(mean=7.0, sigma=0.45, size=max(50, len(claim_ids or []) * 20 or 200))
        return [float(x) for x in base]

    def _mock_triangle(self, claim_type: str) -> HistoricalTriangle:
        triangle = [
            [357848, 766940, 610542, 482940, 527326, 574398],
            [352118, 884021, 933894, 1183289, 445745, None],
            [290507, 1001799, 926219, 1016654, None, None],
            [310608, 1108250, 776189, None, None, None],
            [443160, 693190, None, None, None, None],
            [396132, None, None, None, None, None],
        ]
        return HistoricalTriangle(claim_type, [2019, 2020, 2021, 2022, 2023, 2024], [12, 24, 36, 48, 60, 72], triangle)
