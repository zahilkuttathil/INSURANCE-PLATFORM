"""N+1 query detection and eager-load helpers."""
from __future__ import annotations

import logging
import traceback
from collections import defaultdict
from contextlib import contextmanager
from typing import Iterator
from sqlalchemy import event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import joinedload, selectinload

logger = logging.getLogger(__name__)
_query_counts: dict[str, int] = defaultdict(int)
_installed = False

def _normalize(statement: str) -> str:
    return " ".join(statement.split())[:300]

def install_n_plus_one_detector(engine: Engine, threshold: int = 5, enabled: bool = True) -> None:
    global _installed
    if _installed or not enabled:
        return
    @event.listens_for(engine, "before_cursor_execute")
    def _before_cursor_execute(conn, cursor, statement, parameters, context, executemany):  # type: ignore[no-untyped-def]
        key = _normalize(statement)
        _query_counts[key] += 1
        if _query_counts[key] == threshold:
            logger.warning("possible_n_plus_one query=%s stack=%s", key, "".join(traceback.format_stack(limit=8)))
    _installed = True

def reset_query_counts() -> None:
    _query_counts.clear()

def n_plus_one_findings(threshold: int = 5) -> dict[str, int]:
    return {k: v for k, v in _query_counts.items() if v >= threshold}

def claim_hot_path_options(*attrs):
    return [selectinload(attr) for attr in attrs]

@contextmanager
def query_counter() -> Iterator[dict[str, int]]:
    reset_query_counts()
    yield _query_counts
