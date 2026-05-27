"""Per-dependency circuit breaker."""
from __future__ import annotations

import time
from collections import deque
from enum import Enum
from typing import Callable, TypeVar, Awaitable

T = TypeVar("T")

class CircuitState(str, Enum):
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"

class CircuitOpenError(RuntimeError):
    pass

class CircuitBreaker:
    def __init__(self, name: str, failure_threshold: int = 5, window_seconds: int = 30, recovery_seconds: int = 60) -> None:
        self.name = name
        self.failure_threshold = failure_threshold
        self.window_seconds = window_seconds
        self.recovery_seconds = recovery_seconds
        self.failures: deque[float] = deque()
        self.opened_at: float | None = None
        self.state = CircuitState.CLOSED

    def _refresh(self) -> None:
        now = time.monotonic()
        while self.failures and now - self.failures[0] > self.window_seconds:
            self.failures.popleft()
        if self.state == CircuitState.OPEN and self.opened_at is not None and now - self.opened_at >= self.recovery_seconds:
            self.state = CircuitState.HALF_OPEN

    def before_call(self) -> None:
        self._refresh()
        if self.state == CircuitState.OPEN:
            raise CircuitOpenError(f"Circuit {self.name} is open")

    def record_success(self) -> None:
        self.failures.clear()
        self.opened_at = None
        self.state = CircuitState.CLOSED

    def record_failure(self) -> None:
        self.failures.append(time.monotonic())
        self._refresh()
        if len(self.failures) >= self.failure_threshold:
            self.state = CircuitState.OPEN
            self.opened_at = time.monotonic()

    async def call(self, func: Callable[..., Awaitable[T]], *args, **kwargs) -> T:
        self.before_call()
        try:
            result = await func(*args, **kwargs)
        except Exception:
            self.record_failure()
            raise
        self.record_success()
        return result

BREAKERS = {name: CircuitBreaker(name) for name in ("db", "blob", "cosmos", "mcp")}
