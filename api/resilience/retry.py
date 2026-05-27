"""Retry decorator with exponential backoff and jitter."""
from __future__ import annotations

import asyncio
import random
from functools import wraps
from typing import Callable, TypeVar, Awaitable

T = TypeVar("T")

def retry(max_attempts: int = 3, base_delay: float = 0.1, max_delay: float = 2.0, jitter: float = 0.1, exceptions: tuple[type[BaseException], ...] = (Exception,)):
    def decorator(func: Callable[..., Awaitable[T]]):
        @wraps(func)
        async def wrapper(*args, **kwargs) -> T:
            delay = base_delay
            last: BaseException | None = None
            for attempt in range(max_attempts):
                try:
                    return await func(*args, **kwargs)
                except exceptions as exc:
                    last = exc
                    if attempt == max_attempts - 1:
                        break
                    await asyncio.sleep(min(max_delay, delay) + random.uniform(0, jitter))
                    delay *= 2
            assert last is not None
            raise last
        return wrapper
    return decorator
