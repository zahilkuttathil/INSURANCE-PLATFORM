"""Structured audit logging."""
from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any
from sqlalchemy import DateTime, Index, String
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column
from api.database.base import Base
from api.models._mixins import GUID, JSONType, TimestampMixin, UUIDPrimaryKeyMixin
from api.middleware.tenant import get_current_tenant_id

class AuditLog(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "audit_logs"
    tenant_id: Mapped[str] = mapped_column(String(64), default="default", nullable=False, index=True)
    actor: Mapped[str | None] = mapped_column(String(255), index=True)
    action: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    resource_type: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    resource_id: Mapped[str | None] = mapped_column(String(128), index=True)
    before: Mapped[dict | None] = mapped_column(JSONType)
    after: Mapped[dict | None] = mapped_column(JSONType)
    correlation_id: Mapped[str | None] = mapped_column(String(128), index=True)
    ip: Mapped[str | None] = mapped_column(String(64))
    user_agent: Mapped[str | None] = mapped_column(String(512))
    occurred_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), index=True)
    __table_args__ = (Index("ix_audit_resource_created", "resource_type", "resource_id", "created_at"),)

async def write_audit_log(session: AsyncSession, *, actor: str | None, action: str, resource_type: str, resource_id: str | uuid.UUID | None = None, before: dict[str, Any] | None = None, after: dict[str, Any] | None = None, correlation_id: str | None = None, ip: str | None = None, user_agent: str | None = None, tenant_id: str | None = None) -> AuditLog:
    row = AuditLog(tenant_id=tenant_id or get_current_tenant_id(), actor=actor, action=action, resource_type=resource_type, resource_id=str(resource_id) if resource_id else None, before=before, after=after, correlation_id=correlation_id, ip=ip, user_agent=user_agent, occurred_at=datetime.utcnow())
    session.add(row)
    await session.flush()
    return row
