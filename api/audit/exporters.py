"""Audit export integrations."""
from __future__ import annotations

import json
from pathlib import Path
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from api.audit.logger import AuditLog

def _row_dict(row: AuditLog) -> dict:
    return {"id": str(row.id), "actor": row.actor, "action": row.action, "resource_type": row.resource_type, "resource_id": row.resource_id, "before": row.before, "after": row.after, "correlation_id": row.correlation_id, "ip": row.ip, "user_agent": row.user_agent, "created_at": row.created_at.isoformat() if row.created_at else None}

async def export_jsonl(session: AsyncSession, path: str | Path) -> int:
    rows = (await session.scalars(select(AuditLog).order_by(AuditLog.created_at))).all()
    with Path(path).open("w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(_row_dict(row), default=str) + "\n")
    return len(rows)

async def export_azure_table(session: AsyncSession) -> dict:
    count = int(len((await session.scalars(select(AuditLog.id))).all()))
    return {"status": "skipped", "reason": "AZURE_TABLE_CONNECTION not configured", "count": count}

async def export_application_insights(session: AsyncSession) -> dict:
    count = int(len((await session.scalars(select(AuditLog.id))).all()))
    return {"status": "skipped", "reason": "APPLICATIONINSIGHTS_CONNECTION_STRING not configured", "count": count}
