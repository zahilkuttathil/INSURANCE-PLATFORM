"""JWT / agent authentication middleware.

This middleware does *non-strict* extraction: it attempts to identify the
caller (JWT or agent header) and attaches an `AgentIdentity` (or `None`) to
`request.state.agent_identity`. Enforcement is performed downstream by the
`@agent_only` decorator / `require_agent` dependency.
"""

from __future__ import annotations

import logging

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

from api.security.agent_only import extract_agent_identity

logger = logging.getLogger(__name__)


class AuthMiddleware(BaseHTTPMiddleware):
    """Attach agent identity to every request (does not block unauth requests)."""

    def __init__(self, app: ASGIApp) -> None:
        super().__init__(app)

    async def dispatch(self, request: Request, call_next):  # type: ignore[override]
        try:
            agent = await extract_agent_identity(request)
            request.state.agent_identity = agent
        except HTTPException as exc:
            return JSONResponse(
                status_code=exc.status_code,
                content={"error": "auth_failed", "detail": exc.detail},
            )
        return await call_next(request)
