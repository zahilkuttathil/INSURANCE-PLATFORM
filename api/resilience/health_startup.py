"""Startup health endpoint."""
from __future__ import annotations
from datetime import datetime, timezone
from fastapi import APIRouter

router = APIRouter(tags=["health"])
STARTED_AT = datetime.now(timezone.utc)
WARMUP_COMPLETE = True

@router.get("/health/startup")
async def health_startup() -> dict:
    return {"status": "ok" if WARMUP_COMPLETE else "starting", "started_at": STARTED_AT.isoformat(), "warmup_complete": WARMUP_COMPLETE}
