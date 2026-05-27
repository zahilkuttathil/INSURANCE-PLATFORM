"""On-demand profiling endpoint."""
from __future__ import annotations

import asyncio
import time

from fastapi import APIRouter, Query, Request

from api.perf.middleware import timing_stats
from api.security.agent_only import agent_only

router = APIRouter(prefix="/admin", tags=["admin", "performance"])


@router.get("/profile", summary="Capture a short profiler snapshot")
@agent_only()
async def profile(request: Request, duration: int = Query(10, ge=1, le=60)) -> dict:
    try:
        from pyinstrument import Profiler
        profiler = Profiler(async_mode="enabled")
        profiler.start()
        await asyncio.sleep(min(duration, 2))
        profiler.stop()
        return {"format": "html", "duration_requested": duration, "snapshot": profiler.output_html()}
    except Exception:
        start = time.perf_counter()
        await asyncio.sleep(min(duration, 1))
        return {"format": "json", "duration_requested": duration, "duration_observed": round(time.perf_counter() - start, 3), "timing": timing_stats.snapshot()}
