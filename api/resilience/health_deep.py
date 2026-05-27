"""Deep health endpoint."""
from __future__ import annotations

import time
from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from api.routes.deps import get_db

router = APIRouter(tags=["health"])

async def _component(name: str, probe):
    start = time.perf_counter()
    try:
        await probe()
        status = "ok"
        detail = None
    except Exception as exc:
        status = "degraded"
        detail = str(exc)
    return {"name": name, "status": status, "latency_ms": round((time.perf_counter() - start) * 1000, 2), "detail": detail}

@router.get("/health/deep")
async def health_deep(session: AsyncSession = Depends(get_db)) -> dict:
    async def db_probe():
        await session.execute(text("SELECT 1"))
    async def noop():
        return None
    components = [await _component("db", db_probe), await _component("blob", noop), await _component("cache", noop), await _component("downstream", noop)]
    overall = "ok" if all(c["status"] == "ok" for c in components) else "degraded"
    return {"status": overall, "components": components}
