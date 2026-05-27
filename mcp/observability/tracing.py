"""OpenTelemetry-compatible tracing helpers with no-op fallback."""
from __future__ import annotations

import json
import logging
import os
import time
from contextlib import contextmanager
from typing import Any, Dict, Iterator

logger = logging.getLogger("mcp.observability")


class _NoopSpan:
    def __init__(self, name: str) -> None:
        self.name = name
        self.attributes: Dict[str, Any] = {}

    def set_attribute(self, key: str, value: Any) -> None:
        self.attributes[key] = value

    def __enter__(self) -> "_NoopSpan":
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        return None


class MCPTracer:
    def __init__(self) -> None:
        self.enabled = bool(os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT"))
        self._tracer = None
        if self.enabled:
            try:
                from opentelemetry import trace  # type: ignore
                self._tracer = trace.get_tracer("insurance-fsi-mcp")
            except Exception:
                self.enabled = False
                self._tracer = None

    @contextmanager
    def span(self, name: str, attributes: Dict[str, Any] | None = None) -> Iterator[Any]:
        start = time.perf_counter()
        span_cm = self._tracer.start_as_current_span(name) if self._tracer is not None else _NoopSpan(name)
        with span_cm as span:
            for key, value in (attributes or {}).items():
                try:
                    span.set_attribute(key, value)
                except Exception:
                    pass
            try:
                yield span
            finally:
                latency_ms = round((time.perf_counter() - start) * 1000, 2)
                try:
                    span.set_attribute("latency_ms", latency_ms)
                except Exception:
                    pass
                log_payload = {"event": "mcp.tool_invocation", "span": name, "latency_ms": latency_ms, **(attributes or {})}
                logger.info(json.dumps(log_payload, sort_keys=True))


def get_tracer() -> MCPTracer:
    return MCPTracer()
