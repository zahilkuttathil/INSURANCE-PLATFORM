"""FastAPI application factory and module-level `app` instance."""
from __future__ import annotations
import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.config import get_settings
from api.database.bootstrap import ensure_database
from api.middleware.auth import AuthMiddleware
from api.middleware.error_handler import register_exception_handlers
from api.middleware.logging import RequestLoggingMiddleware
from api.perf.middleware import RequestTimingMiddleware
from api.routes import claims, health, payments, policies, reference_data, underwriting
from api.actuarial import routes as actuarial_routes
from api.events import webhooks
from api.perf import profiler
from api.services.rules_runner import register_all_rules
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    logging.basicConfig(level=getattr(logging, settings.log_level.upper(), logging.INFO), format="%(asctime)s %(levelname)s [%(name)s] %(message)s")
    register_all_rules(); await ensure_database()
    logger.info("starting api env=%s version=%s", settings.app_env, settings.api_version)
    yield
    logger.info("shutting down api")

def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.api_title, version=settings.api_version, docs_url="/docs", redoc_url="/redoc", openapi_url="/openapi.json", lifespan=lifespan)
    app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"], expose_headers=["X-Correlation-ID"])
    app.add_middleware(AuthMiddleware); app.add_middleware(RequestLoggingMiddleware); app.add_middleware(RequestTimingMiddleware); register_exception_handlers(app)
    app.include_router(health.router); app.include_router(claims.router); app.include_router(policies.router); app.include_router(policies.admin_router); app.include_router(underwriting.router); app.include_router(underwriting.mortgage_router); app.include_router(underwriting.legacy_mortgage_router); app.include_router(payments.router); app.include_router(reference_data.router); app.include_router(actuarial_routes.router); app.include_router(webhooks.router); app.include_router(profiler.router)
    try:
        from api.mcp.router import mcp_router
        app.include_router(mcp_router, prefix="/mcp")
    except Exception as exc:
        logger.warning("MCP router unavailable: %s", exc)
    @app.get("/", tags=["meta"], summary="Service banner")
    async def _root() -> dict[str, str]:
        return {"service": settings.api_title, "version": settings.api_version, "docs": "/docs", "health": "/health"}
    return app
app = create_app()
