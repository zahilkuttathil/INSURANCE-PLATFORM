"""Distributed lock strategies for claim orchestration."""
from __future__ import annotations

import asyncio
import os
import time
import uuid
from typing import Protocol

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


class LockStrategy(Protocol):
    async def acquire(self, key: str, timeout_seconds: float = 0) -> bool: ...
    async def release(self, key: str) -> None: ...


class InMemoryLock:
    _locks: set[str] = set()
    _guard = asyncio.Lock()

    async def acquire(self, key: str, timeout_seconds: float = 0) -> bool:
        deadline = time.monotonic() + timeout_seconds
        while True:
            async with self._guard:
                if key not in self._locks:
                    self._locks.add(key)
                    return True
            if timeout_seconds <= 0 or time.monotonic() >= deadline:
                return False
            await asyncio.sleep(0.01)

    async def release(self, key: str) -> None:
        async with self._guard:
            self._locks.discard(key)


class PostgresAdvisoryLock:
    def __init__(self, session: AsyncSession, transactional: bool = True) -> None:
        self.session = session
        self.transactional = transactional
        self._held: set[str] = set()

    async def acquire(self, key: str, timeout_seconds: float = 0) -> bool:
        if self.session.bind and self.session.bind.dialect.name != "postgresql":
            return await InMemoryLock().acquire(key, timeout_seconds)
        if self.transactional:
            ok = await self.session.scalar(text("SELECT pg_try_advisory_xact_lock(hashtext(:key))"), {"key": key})
            return bool(ok)
        await self.session.execute(text("SELECT pg_advisory_lock(hashtext(:key))"), {"key": key})
        self._held.add(key)
        return True

    async def release(self, key: str) -> None:
        if self.session.bind and self.session.bind.dialect.name != "postgresql":
            await InMemoryLock().release(key)
            return
        if key in self._held:
            await self.session.execute(text("SELECT pg_advisory_unlock(hashtext(:key))"), {"key": key})
            self._held.discard(key)


class RedisLock:
    def __init__(self, url: str | None = None, ttl_ms: int = 30000) -> None:
        self.url = url or os.getenv("REDIS_URL")
        self.ttl_ms = ttl_ms
        self._tokens: dict[str, str] = {}
        try:
            import redis.asyncio as redis  # type: ignore
        except ImportError as exc:  # pragma: no cover
            raise RuntimeError("redis package is required for RedisLock") from exc
        if not self.url:
            raise ValueError("REDIS_URL is required")
        self.client = redis.from_url(self.url)

    async def acquire(self, key: str, timeout_seconds: float = 0) -> bool:
        token = uuid.uuid4().hex
        deadline = time.monotonic() + timeout_seconds
        while True:
            ok = await self.client.set(f"lock:{key}", token, nx=True, px=self.ttl_ms)
            if ok:
                self._tokens[key] = token
                return True
            if timeout_seconds <= 0 or time.monotonic() >= deadline:
                return False
            await asyncio.sleep(0.05)

    async def release(self, key: str) -> None:
        token = self._tokens.pop(key, None)
        if not token:
            return
        script = "if redis.call('get', KEYS[1]) == ARGV[1] then return redis.call('del', KEYS[1]) else return 0 end"
        await self.client.eval(script, 1, f"lock:{key}", token)


def get_lock_strategy(session: AsyncSession | None = None) -> LockStrategy:
    if os.getenv("REDIS_URL"):
        try:
            return RedisLock()
        except Exception:
            pass
    if session is not None:
        return PostgresAdvisoryLock(session)
    return InMemoryLock()
