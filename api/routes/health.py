"""Health, version, metrics, and agent diagnostic endpoints."""
from __future__ import annotations
from fastapi import APIRouter, Depends, Request
from fastapi.responses import PlainTextResponse
from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession
from api.config import get_settings
from api.models.claim import Claim
from api.models.payment import Payment
from api.models.policy import Policy
from api.routes.deps import get_db
from api.schemas.common import HealthResponse, VersionResponse
from api.perf.middleware import timing_stats
from api.jobs.queue import queue_depth
from api.audit.logger import AuditLog
from api.security.agent_only import agent_only

router = APIRouter(tags=["health"])

@router.get("/health", response_model=HealthResponse, summary="Liveness probe")
async def health(session: AsyncSession = Depends(get_db)) -> HealthResponse:
    await session.execute(text("SELECT 1"))
    settings = get_settings()
    return HealthResponse(status="ok", service="insurance-fsi-api", version=settings.api_version, environment=settings.app_env)

@router.get("/api/version", response_model=VersionResponse, summary="API version")
async def version() -> VersionResponse:
    settings = get_settings(); return VersionResponse(name=settings.api_title, version=settings.api_version)

@router.get("/api/health/database", summary="Database health")
async def db_health(session: AsyncSession = Depends(get_db)) -> dict[str, str]:
    await session.execute(text("SELECT 1")); return {"status":"ok", "detail":"DB ping succeeded"}

@router.get("/api/metrics", summary="System metrics", response_model=None)
async def metrics(request: Request, session: AsyncSession = Depends(get_db)):
    open_claims = int(await session.scalar(select(func.count()).select_from(Claim).where(Claim.status.in_(["received","adjudicated","needs_attention","reopened"]))) or 0)
    pending_payments = int(await session.scalar(select(func.count()).select_from(Payment).where(Payment.status == "pending")) or 0)
    policies = int(await session.scalar(select(func.count()).select_from(Policy).where(Policy.status == "active")) or 0)
    audit_events = int(await session.scalar(select(func.count()).select_from(AuditLog)) or 0)
    timing = timing_stats.snapshot()
    total_requests = int(timing.get("overall", {}).get("count", 0) or 0)
    payload = {
        "status":"ok",
        "open_claims":open_claims,
        "pending_payments":pending_payments,
        "active_policies":policies,
        "phase":"phase-5",
        "request_rate": total_requests,
        "error_rate": 0.0,
        "latency": timing,
        "timing": timing,
        "active_connections": 0,
        "queue_depth": queue_depth(),
        "audit_log_throughput": audit_events,
    }
    if "text/plain" in request.headers.get("accept", "") or "prometheus" in request.headers.get("accept", ""):
        lines = [
            f"insurance_open_claims {open_claims}",
            f"insurance_pending_payments {pending_payments}",
            f"insurance_active_policies {policies}",
            f"insurance_request_rate {total_requests}",
            "insurance_error_rate 0",
            f"insurance_queue_depth {queue_depth()}",
            f"insurance_audit_log_throughput {audit_events}",
            f"insurance_latency_p95_ms {timing.get('overall', {}).get('p95_ms', 0)}",
        ]
        return PlainTextResponse("\n".join(lines) + "\n", media_type="text/plain; version=0.0.4")
    return payload

@router.get("/api/whoami", summary="Echo the authenticated agent identity")
@agent_only()
async def whoami(request: Request) -> dict[str, object]:
    agent = request.state.agent_identity
    return {"agent_id": agent.agent_id, "agent_type": agent.agent_type.value, "issuer": agent.issuer, "scopes": agent.scopes}

@router.get("/api/agent/whoami", summary="Legacy agent identity endpoint")
@agent_only()
async def whoami_legacy(request: Request) -> dict[str, object]:
    return await whoami(request)
