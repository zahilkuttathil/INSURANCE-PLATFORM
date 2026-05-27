"""Voice-agent observability helpers."""
from __future__ import annotations

import json
import logging
import os
import time
from contextlib import contextmanager
from typing import Any, Dict, Iterator

logger = logging.getLogger("voice_agent.observability")


@contextmanager
def voice_span(name: str, attributes: Dict[str, Any] | None = None) -> Iterator[None]:
    start = time.perf_counter()
    try:
        yield
    finally:
        payload = {"event": "voice.span", "span": name, "latency_ms": round((time.perf_counter() - start) * 1000, 2), "otel_enabled": bool(os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT")), **(attributes or {})}
        logger.info(json.dumps(payload, sort_keys=True))
