"""Strict request timeout middleware."""
from __future__ import annotations

import asyncio
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

class TimeoutMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, default_timeout: float = 30.0) -> None:
        super().__init__(app)
        self.default_timeout = default_timeout

    async def dispatch(self, request: Request, call_next):  # type: ignore[override]
        overrides = getattr(request.app.state, "timeout_overrides", {}) or {}
        timeout = self.default_timeout
        for prefix, value in overrides.items():
            if request.url.path.startswith(prefix):
                timeout = float(value)
        try:
            return await asyncio.wait_for(call_next(request), timeout=timeout)
        except asyncio.TimeoutError:
            return JSONResponse({"error": "timeout", "detail": "Request exceeded timeout"}, status_code=504)
