"""In-process request timing middleware."""
from __future__ import annotations

import statistics
import time
from collections import defaultdict, deque
from typing import Deque

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request


class TimingStats:
    def __init__(self, maxlen: int = 1000) -> None:
        self.samples: dict[str, Deque[float]] = defaultdict(lambda: deque(maxlen=maxlen))

    def record(self, route: str, duration_ms: float) -> None:
        self.samples[route].append(duration_ms)

    def snapshot(self) -> dict:
        routes: dict[str, dict] = {}
        all_values: list[float] = []
        for route, values in self.samples.items():
            vals = list(values)
            all_values.extend(vals)
            routes[route] = _summary(vals)
        return {"routes": routes, "overall": _summary(all_values)}


def _summary(values: list[float]) -> dict:
    if not values:
        return {"count": 0, "p50_ms": 0, "p95_ms": 0, "p99_ms": 0}
    vals = sorted(values)
    def pct(p: float) -> float:
        idx = min(len(vals) - 1, int(round((len(vals) - 1) * p)))
        return round(vals[idx], 3)
    return {"count": len(vals), "p50_ms": pct(0.50), "p95_ms": pct(0.95), "p99_ms": pct(0.99), "avg_ms": round(statistics.fmean(vals), 3)}


timing_stats = TimingStats()


class RequestTimingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):  # type: ignore[override]
        start = time.perf_counter()
        response = await call_next(request)
        duration_ms = (time.perf_counter() - start) * 1000
        route = request.scope.get("route")
        route_name = getattr(route, "path", request.url.path)
        timing_stats.record(str(route_name), duration_ms)
        response.headers["X-Process-Time-Ms"] = f"{duration_ms:.3f}"
        return response
