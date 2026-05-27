"""Cache backends with local and Redis implementations."""
from __future__ import annotations

import os
import time
from abc import ABC, abstractmethod
from functools import lru_cache
from typing import Any


class CacheBackend(ABC):
    @abstractmethod
    async def get(self, key: str) -> Any | None: ...
    @abstractmethod
    async def set(self, key: str, value: Any, ttl: int) -> None: ...
    @abstractmethod
    async def delete(self, key: str) -> None: ...


class InMemoryCache(CacheBackend):
    def __init__(self) -> None:
        self._data: dict[str, tuple[float, Any]] = {}

    async def get(self, key: str) -> Any | None:
        item = self._data.get(key)
        if not item:
            return None
        expires, value = item
        if expires < time.time():
            self._data.pop(key, None)
            return None
        return value

    async def set(self, key: str, value: Any, ttl: int) -> None:
        self._data[key] = (time.time() + ttl, value)

    async def delete(self, key: str) -> None:
        self._data.pop(key, None)

    def clear(self) -> None:
        self._data.clear()


class RedisCache(CacheBackend):
    def __init__(self, url: str) -> None:
        import pickle
        import redis.asyncio as redis  # type: ignore
        self._pickle = pickle
        self.client = redis.from_url(url)

    async def get(self, key: str) -> Any | None:
        raw = await self.client.get(key)
        return self._pickle.loads(raw) if raw else None

    async def set(self, key: str, value: Any, ttl: int) -> None:
        await self.client.set(key, self._pickle.dumps(value), ex=ttl)

    async def delete(self, key: str) -> None:
        await self.client.delete(key)


@lru_cache(maxsize=1)
def get_cache_backend() -> CacheBackend:
    url = os.getenv("REDIS_URL")
    if url:
        try:
            return RedisCache(url)
        except Exception:
            pass
    return InMemoryCache()
