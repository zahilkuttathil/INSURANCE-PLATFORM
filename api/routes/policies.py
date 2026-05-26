"""Policy endpoints (Phase 1 stubs)."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, HTTPException, Query, Request, status

from api.schemas.common import StubResponse
from api.schemas.policy import PolicyCreateRequest, PolicyResponse, PolicyUpdateRequest

router = APIRouter(prefix="/api/policies", tags=["policies"])


def _stub(request: Request) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail={
            "error": "not_implemented",
            "detail": "Endpoint stubbed for Phase 1",
            "endpoint": request.url.path,
            "phase": "phase-1",
        },
    )


@router.get("", response_model=list[PolicyResponse], summary="List policies")
async def list_policies(
    request: Request,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=500),
    domain: str | None = Query(default=None),
) -> list[PolicyResponse]:
    raise _stub(request)


@router.post(
    "",
    response_model=PolicyResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create policy",
)
async def create_policy(request: Request, payload: PolicyCreateRequest) -> PolicyResponse:
    raise _stub(request)


@router.get("/{policy_id}", response_model=PolicyResponse, summary="Get policy")
async def get_policy(request: Request, policy_id: uuid.UUID) -> PolicyResponse:
    raise _stub(request)


@router.put("/{policy_id}", response_model=PolicyResponse, summary="Update policy")
async def update_policy(
    request: Request, policy_id: uuid.UUID, payload: PolicyUpdateRequest
) -> PolicyResponse:
    raise _stub(request)


@router.delete(
    "/{policy_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete policy",
)
async def delete_policy(request: Request, policy_id: uuid.UUID) -> None:
    raise _stub(request)


@router.get(
    "/{policy_id}/coverage",
    response_model=StubResponse,
    summary="Get coverage details",
)
async def get_coverage(request: Request, policy_id: uuid.UUID) -> StubResponse:
    raise _stub(request)


@router.post(
    "/{policy_id}/validate",
    response_model=StubResponse,
    summary="Validate coverage for a claim",
)
async def validate_coverage(
    request: Request, policy_id: uuid.UUID, payload: dict
) -> StubResponse:
    raise _stub(request)


# Admin sub-router (RAG re-index)
admin_router = APIRouter(prefix="/api/admin/policies", tags=["policies", "admin"])


@admin_router.post("/reindex", response_model=StubResponse, summary="Re-index policies for RAG")
async def reindex_policies(request: Request) -> StubResponse:
    raise _stub(request)


@admin_router.get("/index-stats", response_model=StubResponse, summary="Vector index stats")
async def index_stats(request: Request) -> StubResponse:
    raise _stub(request)
