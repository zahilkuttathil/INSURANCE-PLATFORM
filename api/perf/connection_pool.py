"""Database connection-pool tuning."""
from __future__ import annotations
import os

def pool_options(is_sqlite: bool) -> dict[str, int]:
    if is_sqlite:
        return {}
    return {
        "pool_size": int(os.getenv("DB_POOL_SIZE", "20")),
        "max_overflow": int(os.getenv("DB_MAX_OVERFLOW", "10")),
        "pool_recycle": int(os.getenv("DB_POOL_RECYCLE", "3600")),
        "pool_pre_ping": True,
    }
