"""CSRF token helpers and middleware for cookie-auth flows."""
from __future__ import annotations

import hmac
import secrets
from fastapi import APIRouter, HTTPException, Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from starlette.types import ASGIApp

CSRF_COOKIE = "csrf_token"
CSRF_HEADER = "x-csrf-token"
SAFE_METHODS = {"GET", "HEAD", "OPTIONS", "TRACE"}
router = APIRouter(prefix="/api/security", tags=["security"])

def issue_csrf_token(response: Response) -> str:
    token = secrets.token_urlsafe(32)
    response.set_cookie(CSRF_COOKIE, token, httponly=True, secure=False, samesite="strict")
    return token

def verify_csrf_token(request: Request) -> None:
    cookie = request.cookies.get(CSRF_COOKIE)
    header = request.headers.get(CSRF_HEADER)
    if not cookie or not header or not hmac.compare_digest(cookie, header):
        raise HTTPException(status_code=403, detail="CSRF token missing or invalid")

class CSRFMiddleware(BaseHTTPMiddleware):
    def __init__(self, app: ASGIApp) -> None:
        super().__init__(app)

    async def dispatch(self, request: Request, call_next):  # type: ignore[override]
        has_cookie_auth = bool(request.cookies.get("session") or request.cookies.get("access_token"))
        if has_cookie_auth and request.method not in SAFE_METHODS:
            try:
                verify_csrf_token(request)
            except HTTPException as exc:
                return JSONResponse({"error": "csrf_failed", "detail": exc.detail}, status_code=exc.status_code)
        return await call_next(request)

@router.get("/csrf-token")
async def csrf_token(response: Response) -> dict[str, str]:
    return {"csrf_token": issue_csrf_token(response)}
