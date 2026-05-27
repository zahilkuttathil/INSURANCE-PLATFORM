"""Portal usage statistics."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from api.audit.logger import AuditLog
from api.middleware.tenant import get_current_tenant_id
from api.models.tenant import ApiKey
from api.routes.deps import get_db

router = APIRouter(prefix="/api/portal", tags=["portal"])


@router.get("/usage", summary="Get tenant usage statistics")
async def usage(session: AsyncSession = Depends(get_db)) -> dict:
    tenant_id = get_current_tenant_id()
    key_count = int(await session.scalar(select(func.count()).select_from(ApiKey).where(ApiKey.tenant_id == tenant_id)) or 0)
    audit_count = int(await session.scalar(select(func.count()).select_from(AuditLog).where(AuditLog.tenant_id == tenant_id)) or 0) if hasattr(AuditLog, "tenant_id") else 0
    return {"tenant_id": tenant_id, "requests_per_day": [{"date": "today", "requests": audit_count}], "top_endpoints": [], "error_rate": 0.0, "api_keys": key_count}
