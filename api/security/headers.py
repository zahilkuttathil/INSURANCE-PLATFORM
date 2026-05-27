"""Security response headers middleware."""
from __future__ import annotations

from collections.abc import Callable
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from starlette.types import ASGIApp

DEFAULT_SECURITY_HEADERS = {
    "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
    "Content-Security-Policy": "default-src 'self'; frame-ancestors 'none'; object-src 'none'",
}

class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Apply conservative security headers to every response.

    Per-route overrides can be supplied on ``app.state.security_header_overrides``
    as ``{path_prefix: {header: value_or_None}}``. A ``None`` value suppresses a
    header for that route prefix.
    """

    def __init__(self, app: ASGIApp, headers: dict[str, str] | None = None) -> None:
        super().__init__(app)
        self.headers = headers or DEFAULT_SECURITY_HEADERS

    async def dispatch(self, request: Request, call_next: Callable) -> Response:  # type: ignore[override]
        response = await call_next(request)
        effective = dict(self.headers)
        overrides = getattr(request.app.state, "security_header_overrides", {}) or {}
        for prefix, values in overrides.items():
            if request.url.path.startswith(prefix):
                for key, value in values.items():
                    if value is None:
                        effective.pop(key, None)
                    else:
                        effective[key] = value
        for key, value in effective.items():
            response.headers.setdefault(key, value)
        return response
