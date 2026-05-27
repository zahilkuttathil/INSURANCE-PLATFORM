"""Centralized exception → JSON response handlers."""

from __future__ import annotations

import logging

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)


def _correlation_id(request: Request) -> str | None:
    return getattr(request.state, "correlation_id", None)


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(HTTPException)
    async def _http_exc(request: Request, exc: HTTPException) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": _slug(exc.status_code),
                "detail": exc.detail,
                "correlation_id": _correlation_id(request),
            },
        )

    @app.exception_handler(RequestValidationError)
    async def _validation_exc(request: Request, exc: RequestValidationError) -> JSONResponse:
        def _json_safe(value):
            if isinstance(value, dict):
                return {k: _json_safe(v) for k, v in value.items()}
            if isinstance(value, list):
                return [_json_safe(v) for v in value]
            if isinstance(value, BaseException):
                return str(value)
            return value

        return JSONResponse(
            status_code=422,
            content={
                "error": "validation_error",
                "detail": _json_safe(exc.errors()),
                "correlation_id": _correlation_id(request),
            },
        )

    @app.exception_handler(NotImplementedError)
    async def _notimpl(request: Request, exc: NotImplementedError) -> JSONResponse:
        return JSONResponse(
            status_code=501,
            content={
                "error": "not_implemented",
                "detail": str(exc) or "Endpoint stubbed for Phase 1",
                "endpoint": request.url.path,
                "phase": "phase-1",
                "correlation_id": _correlation_id(request),
            },
        )

    @app.exception_handler(Exception)
    async def _unhandled(request: Request, exc: Exception) -> JSONResponse:
        logger.exception("unhandled_exception path=%s", request.url.path)
        return JSONResponse(
            status_code=500,
            content={
                "error": "internal_server_error",
                "detail": "An unexpected error occurred.",
                "correlation_id": _correlation_id(request),
            },
        )


_STATUS_SLUGS = {
    400: "bad_request",
    401: "unauthorized",
    403: "forbidden",
    404: "not_found",
    409: "conflict",
    422: "unprocessable_entity",
    429: "rate_limited",
    500: "internal_server_error",
    501: "not_implemented",
    503: "service_unavailable",
}


def _slug(status: int) -> str:
    return _STATUS_SLUGS.get(status, f"http_{status}")
