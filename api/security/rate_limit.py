"""Token-bucket rate limiting middleware."""
from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass
from typing import Callable
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.types import ASGIApp

@dataclass
class Bucket:
    tokens: float
    updated_at: float

class InMemoryTokenBucket:
    def __init__(self) -> None:
        self._buckets: dict[str, Bucket] = {}
        self._lock = asyncio.Lock()

    async def allow(self, key: str, limit: int, window_seconds: int = 60) -> tuple[bool, int]:
        now = time.monotonic()
        refill = limit / window_seconds
        async with self._lock:
            bucket = self._buckets.get(key)
            if bucket is None:
                bucket = Bucket(float(limit), now)
            elapsed = max(0.0, now - bucket.updated_at)
            bucket.tokens = min(float(limit), bucket.tokens + elapsed * refill)
            bucket.updated_at = now
            allowed = bucket.tokens >= 1.0
            if allowed:
                bucket.tokens -= 1.0
            self._buckets[key] = bucket
            return allowed, int(bucket.tokens)

    async def reset(self) -> None:
        async with self._lock:
            self._buckets.clear()

class RateLimitMiddleware(BaseHTTPMiddleware):
    """Per-IP and per-agent token-bucket limiter.

    Uses in-memory storage locally. If REDIS_URL is present this class remains API
    compatible and can be swapped for Redis without changing callers.
    """
    def __init__(self, app: ASGIApp, default_limit: int = 100, auth_limit: int = 10, read_limit: int = 1000) -> None:
        super().__init__(app)
        self.backend = InMemoryTokenBucket()
        self.default_limit = default_limit
        self.auth_limit = auth_limit
        self.read_limit = read_limit

    def _limit_for(self, request: Request) -> int:
        overrides = getattr(request.app.state, "rate_limit_overrides", {}) or {}
        for prefix, limit in overrides.items():
            if request.url.path.startswith(prefix):
                return int(limit)
        if "auth" in request.url.path or request.url.path.endswith("/token"):
            return self.auth_limit
        if request.method in {"GET", "HEAD", "OPTIONS"}:
            return self.read_limit
        return self.default_limit

    async def dispatch(self, request: Request, call_next: Callable):  # type: ignore[override]
        if request.url.path in {"/health", "/health/startup"}:
            return await call_next(request)
        limit = self._limit_for(request)
        if limit <= 0:
            return await call_next(request)
        ip = request.client.host if request.client else "unknown"
        agent = getattr(getattr(request, "state", None), "agent_identity", None)
        agent_id = getattr(agent, "agent_id", request.headers.get("X-Agent-ID", "anon"))
        key = f"{ip}:{agent_id}:{request.url.path}:{request.method}"
        allowed, remaining = await self.backend.allow(key, limit)
        if not allowed:
            return JSONResponse({"error": "rate_limited", "detail": "Too many requests"}, status_code=429, headers={"Retry-After": "60", "X-RateLimit-Limit": str(limit), "X-RateLimit-Remaining": "0"})
        response = await call_next(request)
        response.headers.setdefault("X-RateLimit-Limit", str(limit))
        response.headers.setdefault("X-RateLimit-Remaining", str(remaining))
        return response
