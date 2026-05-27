"""Deprecation helpers for versioned API routes."""
from __future__ import annotations

from functools import wraps
from typing import Any, Awaitable, Callable

from fastapi import Response


def deprecated(*, sunset_date: str, replacement: str) -> Callable[[Callable[..., Awaitable[Any]]], Callable[..., Awaitable[Any]]]:
    """Mark an endpoint deprecated and emit RFC-compatible response headers."""

    def decorator(func: Callable[..., Awaitable[Any]]) -> Callable[..., Awaitable[Any]]:
        setattr(func, "deprecated", True)
        setattr(func, "sunset_date", sunset_date)
        setattr(func, "replacement", replacement)

        @wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            response = kwargs.get("response")
            if response is None:
                for arg in args:
                    if isinstance(arg, Response):
                        response = arg
                        break
            result = await func(*args, **kwargs)
            if response is not None:
                response.headers["Deprecation"] = "true"
                response.headers["Sunset"] = sunset_date
                response.headers.append("Link", f'<{replacement}>; rel="successor-version"')
            return result

        setattr(wrapper, "deprecated", True)
        setattr(wrapper, "sunset_date", sunset_date)
        setattr(wrapper, "replacement", replacement)
        return wrapper

    return decorator
