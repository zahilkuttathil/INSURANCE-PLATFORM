"""Integration test environment configuration."""
from __future__ import annotations

import os

os.environ.setdefault("JWT_SECRET", "unit-test-secret")
os.environ.setdefault("JWT_ISSUER", "insurance-fsi-platform")
os.environ.setdefault("JWT_AUDIENCE", "insurance-fsi-api")
os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
os.environ.setdefault("APP_ENV", "test")
