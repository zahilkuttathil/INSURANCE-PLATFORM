"""Async SQLAlchemy 2.0 engine + session factory."""

from __future__ import annotations

from typing import AsyncIterator, Optional
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool
from api.perf.connection_pool import pool_options

from api.config import Settings, get_settings

_engine: Optional[AsyncEngine] = None
_sessionmaker: Optional[async_sessionmaker[AsyncSession]] = None


def get_engine(settings: Optional[Settings] = None) -> AsyncEngine:
    """Lazy-initialize and return the process-wide async engine."""
    global _engine
    if _engine is None:
        settings = settings or get_settings()
        connect_args: dict[str, object] = {}
        engine_kwargs: dict[str, object] = {}
        if settings.is_sqlite:
            connect_args["check_same_thread"] = False
            if ":memory:" in settings.database_url:
                engine_kwargs["poolclass"] = StaticPool
        engine_kwargs.update(pool_options(settings.is_sqlite))
        _engine = create_async_engine(
            settings.database_url,
            echo=settings.database_echo,
            future=True,
            connect_args=connect_args,
            **engine_kwargs,
        )
        try:
            from api.perf.query_optimizer import install_n_plus_one_detector
            install_n_plus_one_detector(_engine.sync_engine, enabled=settings.app_env.lower() in {"development", "test"})
        except Exception:
            pass
    return _engine


def get_sessionmaker(settings: Optional[Settings] = None) -> async_sessionmaker[AsyncSession]:
    """Return the process-wide async session factory."""
    global _sessionmaker
    if _sessionmaker is None:
        _sessionmaker = async_sessionmaker(
            bind=get_engine(settings), expire_on_commit=False, autoflush=False, autocommit=False
        )
    return _sessionmaker

SessionLocal = get_sessionmaker

async def get_session() -> AsyncIterator[AsyncSession]:
    """FastAPI dependency yielding a transactional session."""
    factory = get_sessionmaker()
    async with factory() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise

async def reset_engine() -> None:
    """Reset module-level engine + sessionmaker. Used by tests."""
    global _engine, _sessionmaker
    if _engine is not None:
        await _engine.dispose()
    _engine = None
    _sessionmaker = None
