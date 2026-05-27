"""Audit middleware for write operations."""
from __future__ import annotations

import re
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from api.audit.logger import write_audit_log
from api.database.session import get_sessionmaker

RESOURCE_RE = re.compile(r"^/api/(?P<resource>claims|policies|payments|tenants|bulk|underwriting(?:_applications)?)(?:/(?P<id>[^/?]+))?")
WRITE_METHODS = {"POST", "PUT", "PATCH", "DELETE"}

class AuditMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):  # type: ignore[override]
        match = RESOURCE_RE.match(request.url.path)
        should_audit = request.method in WRITE_METHODS and match is not None
        response = await call_next(request)
        if should_audit and response.status_code < 500:
            factory = get_sessionmaker()
            async with factory() as session:
                agent = getattr(request.state, "agent_identity", None)
                actor = getattr(agent, "agent_id", None) or request.headers.get("X-Agent-ID") or "anonymous"
                await write_audit_log(
                    session,
                    actor=actor,
                    action=request.method.lower(),
                    resource_type=match.group("resource"),
                    resource_id=match.group("id"),
                    before=None,
                    after={"status_code": response.status_code},
                    correlation_id=request.headers.get("X-Correlation-ID"),
                    ip=request.client.host if request.client else None,
                    user_agent=request.headers.get("user-agent"),
                )
                await session.commit()
        return response
