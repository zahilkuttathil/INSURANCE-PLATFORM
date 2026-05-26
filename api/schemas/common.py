"""Shared Pydantic models."""

from __future__ import annotations

from typing import Generic, List, Optional, TypeVar

from pydantic import BaseModel, ConfigDict, Field

T = TypeVar("T")


class HealthResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: str = "ok"
    service: str = "insurance-fsi-api"
    version: str
    environment: str


class VersionResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str
    version: str
    api: str = "v1"


class ErrorResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    error: str
    detail: Optional[str] = None
    correlation_id: Optional[str] = None


class StubResponse(BaseModel):
    """Returned by all Phase-1 stubbed endpoints (HTTP 501)."""

    model_config = ConfigDict(extra="forbid")
    error: str = "not_implemented"
    detail: str = Field(default="Endpoint stubbed for Phase 1 — implementation pending.")
    endpoint: str
    phase: str = "phase-1"


class PaginatedResponse(BaseModel, Generic[T]):
    model_config = ConfigDict(extra="forbid")
    items: List[T]
    total: int
    page: int = 1
    page_size: int = 50
