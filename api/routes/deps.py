"""Route dependencies."""
from __future__ import annotations
from collections.abc import AsyncIterator
from sqlalchemy.ext.asyncio import AsyncSession
from api.database.bootstrap import ensure_database, seed_reference_data
from api.database.session import get_sessionmaker

async def get_db() -> AsyncIterator[AsyncSession]:
    await ensure_database()
    factory = get_sessionmaker()
    async with factory() as session:
        await seed_reference_data(session)
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
