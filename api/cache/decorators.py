"""Caching decorators for FastAPI route handlers."""
from __future__ import annotations

from functools import wraps
from typing import Any, Awaitable, Callable

from fastapi import Response

from api.cache.backend import get_cache_backend


def cached(ttl: int = 60, key_fn: Callable[..., str] | None = None):
    def outer(func: Callable[..., Awaitable[Any]]):
        @wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            response = kwargs.get("response")
            if not isinstance(response, Response):
                response = next((arg for arg in args if isinstance(arg, Response)), None)
            key = key_fn(*args, **kwargs) if key_fn else _default_key(func.__module__, func.__name__, args, kwargs)
            cache = get_cache_backend()
            value = await cache.get(key)
            if value is not None:
                if response:
                    response.headers["X-Cache"] = "HIT"
                return value
            value = await func(*args, **kwargs)
            await cache.set(key, value, ttl)
            if response:
                response.headers["X-Cache"] = "MISS"
            return value
        return wrapper
    return outer


def _default_key(module: str, name: str, args: tuple[Any, ...], kwargs: dict[str, Any]) -> str:
    clean_kwargs = {k: str(v) for k, v in kwargs.items() if k not in {"session", "response", "request"}}
    clean_args = [str(a) for a in args if not isinstance(a, Response)]
    return f"{module}.{name}:{clean_args}:{sorted(clean_kwargs.items())}"
