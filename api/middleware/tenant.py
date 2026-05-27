"""Tenant request-context middleware and helpers."""
from __future__ import annotations

from contextvars import ContextVar
from typing import Optional

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from api.security.jwt import JWTError, decode_token

DEFAULT_TENANT_ID = "default"
_current_tenant: ContextVar[str] = ContextVar("tenant_id", default=DEFAULT_TENANT_ID)
SUSPENDED_TENANTS: set[str] = set()


def get_current_tenant_id() -> str:
    return _current_tenant.get() or DEFAULT_TENANT_ID


def require_same_tenant(resource_tenant_id: Optional[str]) -> None:
    tenant_id = get_current_tenant_id()
    if resource_tenant_id and resource_tenant_id != tenant_id:
        raise HTTPException(status_code=403, detail="Cross-tenant access denied")


class TenantMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):  # type: ignore[override]
        tenant_id = request.headers.get("X-Tenant-ID") or DEFAULT_TENANT_ID
        auth = request.headers.get("Authorization", "")
        if auth.startswith("Bearer "):
            try:
                payload = decode_token(auth[7:])
                tenant_id = str(payload.get("tenant_id") or payload.get("tid") or tenant_id)
            except JWTError:
                pass
        request.state.tenant_id = tenant_id
        token = _current_tenant.set(tenant_id)
        try:
            if tenant_id in SUSPENDED_TENANTS and not request.url.path.startswith("/api/admin/tenants"):
                return JSONResponse({"error": "tenant_suspended", "detail": "Tenant is suspended"}, status_code=402)
            response = await call_next(request)
            response.headers.setdefault("X-Tenant-ID", tenant_id)
            return response
        finally:
            _current_tenant.reset(token)
