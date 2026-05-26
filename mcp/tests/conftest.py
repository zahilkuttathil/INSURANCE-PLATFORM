"""Shared test fixtures."""

from __future__ import annotations

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from mcp.server import router as mcp_router


@pytest.fixture()
def app() -> FastAPI:
    app = FastAPI()
    app.include_router(mcp_router, prefix="/mcp")
    return app


@pytest.fixture()
def client(app: FastAPI) -> TestClient:
    return TestClient(app)


@pytest.fixture()
def agent_headers() -> dict:
    return {"X-Agent-ID": "test-agent", "X-Agent-Type": "copilot"}
