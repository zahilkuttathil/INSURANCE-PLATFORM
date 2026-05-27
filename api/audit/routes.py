"""Audit search routes."""
from __future__ import annotations

from datetime import datetime
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from api.audit.logger import AuditLog
from api.routes.deps import get_db
from api.security.agent_only import agent_only
from api.security.agent_types import AgentType

router = APIRouter(prefix="/api/audit", tags=["audit"])

@router.get("/search")
@agent_only(agent_types=[AgentType.COPILOT, AgentType.FOUNDRY], require_scopes=["audit:read"])
async def search_audit(request: Request, actor: str | None = None, resource: str | None = Query(None), from_: datetime | None = Query(None, alias="from"), to: datetime | None = None, offset: int = Query(0, ge=0), limit: int = Query(50, ge=1, le=500), session: AsyncSession = Depends(get_db)) -> dict:
    stmt = select(AuditLog)
    if actor:
        stmt = stmt.where(AuditLog.actor == actor)
    if resource:
        stmt = stmt.where(AuditLog.resource_type == resource)
    if from_:
        stmt = stmt.where(AuditLog.created_at >= from_)
    if to:
        stmt = stmt.where(AuditLog.created_at <= to)
    rows = (await session.scalars(stmt.order_by(AuditLog.created_at.desc()).offset(offset).limit(limit))).all()
    return {"items": [{"id": str(r.id), "actor": r.actor, "action": r.action, "resource_type": r.resource_type, "resource_id": r.resource_id, "correlation_id": r.correlation_id, "ip": r.ip, "user_agent": r.user_agent, "created_at": r.created_at.isoformat() if r.created_at else None} for r in rows], "total": len(rows), "offset": offset, "limit": limit}
