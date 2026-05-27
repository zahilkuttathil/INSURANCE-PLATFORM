"""In-process queue with a production adapter seam."""
from __future__ import annotations

import asyncio
import uuid
from collections import deque
from typing import Any

from api.jobs.models import Job
from api.middleware.tenant import get_current_tenant_id

_QUEUE: deque[str] = deque()
_JOB_CACHE: dict[str, dict[str, Any]] = {}
_LOCK = asyncio.Lock()


async def enqueue_job(session, job_type: str, payload: dict[str, Any] | None = None) -> Job:
    job = Job(type=job_type, payload=payload or {}, tenant_id=get_current_tenant_id(), status="queued", progress=0)
    session.add(job)
    await session.commit()
    await session.refresh(job)
    async with _LOCK:
        _QUEUE.append(str(job.id))
        _JOB_CACHE[str(job.id)] = {"id": str(job.id), "type": job_type, "status": "queued", "progress": 0}
    return job


async def get_job(session, job_id: str | uuid.UUID) -> Job | None:
    return await session.get(Job, uuid.UUID(str(job_id)))


def queue_depth() -> int:
    return len(_QUEUE)


async def pop_job_id() -> str | None:
    async with _LOCK:
        return _QUEUE.popleft() if _QUEUE else None
