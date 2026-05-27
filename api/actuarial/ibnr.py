"""IBNR calculation using Mack-style chain ladder factors."""
from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np


@dataclass(slots=True)
class IBNRResult:
    development_factors: list[float]
    cumulative_factors: list[float]
    latest_by_year: list[float]
    ultimate_by_year: list[float]
    ibnr_by_year: list[float]
    total_ibnr: float

    def model_dump(self) -> dict:
        return asdict(self)


class IBNRCalculator:
    def calculate(self, triangle: list[list[float | None]]) -> IBNRResult:
        arr = np.array([[np.nan if v is None else float(v) for v in row] for row in triangle], dtype=float)
        n_cols = arr.shape[1]
        factors: list[float] = []
        for col in range(n_cols - 1):
            current = arr[:, col]
            nxt = arr[:, col + 1]
            mask = ~np.isnan(current) & ~np.isnan(nxt) & (current > 0)
            factors.append(float(np.sum(nxt[mask]) / np.sum(current[mask])) if np.any(mask) else 1.0)
        cumulative = [1.0] * n_cols
        tail = 1.0
        for idx in range(n_cols - 2, -1, -1):
            tail *= factors[idx]
            cumulative[idx] = float(tail)
        latest: list[float] = []
        ultimate: list[float] = []
        ibnr: list[float] = []
        for row in arr:
            observed = np.where(~np.isnan(row))[0]
            last = int(observed[-1]) if len(observed) else 0
            latest_value = float(row[last]) if len(observed) else 0.0
            ult = latest_value * cumulative[last]
            latest.append(latest_value)
            ultimate.append(float(ult))
            ibnr.append(float(max(0.0, ult - latest_value)))
        return IBNRResult(factors, cumulative, latest, ultimate, ibnr, float(sum(ibnr)))
