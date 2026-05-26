"""Health, version, and protected agent diagnostic endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Request

from api.config import get_settings
from api.schemas.common import HealthResponse, VersionResponse
from api.security.agent_only import agent_only

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse, summary="Liveness probe")
async def health() -> HealthResponse:
    settings = get_settings()
    return HealthResponse(
        status="ok",
        service="insurance-fsi-api",
        version=settings.api_version,
        environment=settings.app_env,
    )


@router.get("/api/version", response_model=VersionResponse, summary="API version")
async def version() -> VersionResponse:
    settings = get_settings()
    return VersionResponse(name=settings.api_title, version=settings.api_version)


@router.get("/api/health/database", summary="Database health (stub)")
async def db_health() -> dict[str, str]:
    # Phase 1 stub — Phase 2 will connect-test the engine.
    return {"status": "unknown", "detail": "DB ping not implemented in Phase 1"}


@router.get("/api/metrics", summary="System metrics (stub)")
async def metrics() -> dict[str, object]:
    return {"status": "ok", "uptime_seconds": None, "phase": "phase-1"}


@router.get("/api/agent/whoami", summary="Echo the authenticated agent identity")
@agent_only()
async def whoami(request: Request) -> dict[str, object]:
    agent = request.state.agent_identity
    return {
        "agent_id": agent.agent_id,
        "agent_type": agent.agent_type.value,
        "issuer": agent.issuer,
        "scopes": agent.scopes,
    }
