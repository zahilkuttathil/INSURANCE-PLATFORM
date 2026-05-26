"""FastAPI application factory and module-level `app` instance."""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.config import get_settings
from api.middleware.auth import AuthMiddleware
from api.middleware.error_handler import register_exception_handlers
from api.middleware.logging import RequestLoggingMiddleware
from api.routes import claims, health, payments, policies, reference_data, underwriting

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """App lifecycle hook (Phase 1: nothing to warm up)."""
    settings = get_settings()
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )
    logger.info(
        "starting api env=%s version=%s",
        settings.app_env,
        settings.api_version,
    )
    yield
    logger.info("shutting down api")


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title=settings.api_title,
        version=settings.api_version,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["X-Correlation-ID"],
    )

    # Custom middleware (order matters: logging → auth)
    app.add_middleware(AuthMiddleware)
    app.add_middleware(RequestLoggingMiddleware)

    # Exception handlers
    register_exception_handlers(app)

    # Routers
    app.include_router(health.router)
    app.include_router(claims.router)
    app.include_router(policies.router)
    app.include_router(policies.admin_router)
    app.include_router(underwriting.router)
    app.include_router(underwriting.mortgage_router)
    app.include_router(payments.router)
    app.include_router(reference_data.router)

    # MCP routes (owned by the AI / Agent squad — see mcp/ package).
    try:
        from api.mcp.router import mcp_router

        app.include_router(mcp_router, prefix="/mcp")
    except Exception as exc:  # pragma: no cover - defensive, keeps api bootable if mcp deps missing
        logger.warning("MCP router unavailable: %s", exc)

    @app.get("/", tags=["meta"], summary="Service banner")
    async def _root() -> dict[str, str]:
        return {
            "service": settings.api_title,
            "version": settings.api_version,
            "docs": "/docs",
            "health": "/health",
        }

    return app


app = create_app()
