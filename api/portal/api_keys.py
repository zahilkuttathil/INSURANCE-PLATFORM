"""Per-tenant API key issuance endpoints."""
from __future__ import annotations

import hashlib
import hmac
import secrets
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api.models.tenant import ApiKey
from api.middleware.tenant import get_current_tenant_id
from api.routes.deps import get_db

router = APIRouter(prefix="/api/portal/keys", tags=["portal"])


def _digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


@router.post("", status_code=status.HTTP_201_CREATED, summary="Issue a tenant API key")
async def issue_key(payload: dict, request: Request, session: AsyncSession = Depends(get_db)) -> dict:
    tenant_id = get_current_tenant_id()
    raw_key = "ifsi_" + secrets.token_urlsafe(32)
    hmac_secret = secrets.token_urlsafe(32)
    row = ApiKey(tenant_id=tenant_id, name=payload.get("name", "default"), key_prefix=raw_key[:12], key_hash=_digest(raw_key), hmac_secret_hash=_digest(hmac_secret), scopes=payload.get("scopes", ["claims:read"]), last_rotated_at=datetime.now(timezone.utc))
    session.add(row); await session.commit(); await session.refresh(row)
    signature = hmac.new(hmac_secret.encode(), raw_key.encode(), hashlib.sha256).hexdigest()
    return {"id": str(row.id), "tenant_id": tenant_id, "name": row.name, "key": raw_key, "hmac_secret": hmac_secret, "sample_signature": signature, "last_rotated_at": row.last_rotated_at.isoformat()}


@router.get("", summary="List tenant API keys")
async def list_keys(session: AsyncSession = Depends(get_db)) -> dict:
    tenant_id = get_current_tenant_id()
    rows = (await session.scalars(select(ApiKey).where(ApiKey.tenant_id == tenant_id))).all()
    return {"items": [{"id": str(r.id), "name": r.name, "prefix": r.key_prefix, "status": r.status, "last_rotated_at": r.last_rotated_at.isoformat() if r.last_rotated_at else None} for r in rows], "total": len(rows)}


@router.delete("/{key_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Revoke tenant API key")
async def revoke_key(key_id: str, session: AsyncSession = Depends(get_db)) -> None:
    import uuid
    row = await session.get(ApiKey, uuid.UUID(str(key_id)))
    if row is None or row.tenant_id != get_current_tenant_id():
        raise HTTPException(status_code=404, detail="API key not found")
    row.status = "revoked"
    await session.commit()
