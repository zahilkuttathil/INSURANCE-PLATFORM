"""Phase 4 test fixtures."""
from __future__ import annotations
import os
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
    return create_access_token(subject="copilot-agent-test", agent_type="copilot", scopes=["payment:initiate", "claims:write", "audit:read", "admin"], settings=settings)
