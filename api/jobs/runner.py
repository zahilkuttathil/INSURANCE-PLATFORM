"""Development job processor."""
from __future__ import annotations

import asyncio
from api.database.session import get_sessionmaker
from api.jobs.queue import pop_job_id


async def process_one() -> bool:
    job_id = await pop_job_id()
    if not job_id:
        return False
    factory = get_sessionmaker()
    async with factory() as session:
        from api.jobs.queue import get_job
        job = await get_job(session, job_id)
        if not job:
            return False
        try:
            job.status = "running"; job.progress = 50
            await session.commit()
            if job.type == "export":
                job.result = {"export_path": f"exports/{job.id}.json", "format": (job.payload or {}).get("format", "json")}
            elif job.type == "bulk_import":
                job.result = {"imported": len((job.payload or {}).get("items", []))}
            elif job.type == "reindex_rag":
                job.result = {"indexed": True}
            else:
                job.result = {"ok": True}
            job.status = "succeeded"; job.progress = 100
        except Exception as exc:  # pragma: no cover
            job.status = "failed"; job.error = str(exc)
        await session.commit()
        return True


async def run_forever(interval: float = 1.0) -> None:
    while True:
        processed = await process_one()
        if not processed:
            await asyncio.sleep(interval)


if __name__ == "__main__":
    asyncio.run(run_forever())
