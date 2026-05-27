from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

os.environ.setdefault("JWT_SECRET", "unit-test-secret")
os.environ.setdefault("JWT_ISSUER", "insurance-fsi-platform")
os.environ.setdefault("JWT_AUDIENCE", "insurance-fsi-api")
os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
os.environ.setdefault("APP_ENV", "test")

import pytest
from fastapi.testclient import TestClient

from api.main import app
from api.security.jwt import create_access_token


@pytest.fixture()
def client() -> TestClient:
    return TestClient(app)


@pytest.fixture()
def agent_headers() -> dict[str, str]:
    token = create_access_token("launch-agent", agent_type="copilot", scopes=["claims:write", "payment:initiate", "audit:read"], extra_claims={"tenant_id": "launch"})
    return {"Authorization": f"Bearer {token}"}
