"""Pytest fixtures.

We force a stable JWT secret and an in-memory SQLite URL before any application
modules are imported so settings cache against the test environment.
"""

from __future__ import annotations

import os

# Set env *before* importing the app so Settings.lru_cache binds correctly.
os.environ.setdefault("JWT_SECRET", "unit-test-secret")
os.environ.setdefault("JWT_ISSUER", "insurance-fsi-platform")
os.environ.setdefault("JWT_AUDIENCE", "insurance-fsi-api")
os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
os.environ.setdefault("APP_ENV", "test")

import pytest
from fastapi.testclient import TestClient

from api.config import get_settings
from api.main import app
from api.security.jwt import create_access_token


@pytest.fixture(scope="session")
def settings():
    return get_settings()


@pytest.fixture()
def client() -> TestClient:
    return TestClient(app)


@pytest.fixture()
def copilot_token(settings) -> str:
    return create_access_token(
        subject="copilot-agent-test",
        agent_type="copilot",
        scopes=["payment:initiate", "claims:write"],
        settings=settings,
    )


@pytest.fixture()
def foundry_token(settings) -> str:
    return create_access_token(
        subject="foundry-agent-test",
        agent_type="foundry",
        scopes=["claims:write"],
        settings=settings,
    )
