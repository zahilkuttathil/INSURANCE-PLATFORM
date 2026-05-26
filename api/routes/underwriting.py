"""Underwriting endpoints (Phase 1 stubs) — L&H and Mortgage."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, HTTPException, Query, Request, status

from api.schemas.common import StubResponse
from api.schemas.underwriting import (
    UnderwritingAnalyzeRequest,
    UnderwritingApplicationResponse,
    UnderwritingDecisionRequest,
)

router = APIRouter(prefix="/api/underwriting", tags=["underwriting"])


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


@router.get(
    "/applications",
    response_model=list[UnderwritingApplicationResponse],
    summary="List underwriting applications",
)
async def list_applications(
    request: Request,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=500),
    status_filter: str | None = Query(default=None, alias="status"),
) -> list[UnderwritingApplicationResponse]:
    raise _stub(request)


@router.get(
    "/applications/{application_id}",
    response_model=UnderwritingApplicationResponse,
    summary="Get underwriting application",
)
async def get_application(
    request: Request, application_id: uuid.UUID
) -> UnderwritingApplicationResponse:
    raise _stub(request)


@router.post(
    "/analyze",
    response_model=StubResponse,
    summary="Analyze APS documents",
)
async def analyze(request: Request, payload: UnderwritingAnalyzeRequest) -> StubResponse:
    raise _stub(request)


@router.post(
    "/evaluate",
    response_model=StubResponse,
    summary="Medical risk evaluation",
)
async def evaluate(request: Request, payload: UnderwritingAnalyzeRequest) -> StubResponse:
    raise _stub(request)


@router.get(
    "/requirements",
    response_model=StubResponse,
    summary="Required documentation per product",
)
async def requirements(request: Request, product: str = Query(...)) -> StubResponse:
    raise _stub(request)


@router.post(
    "/decisions",
    response_model=UnderwritingApplicationResponse,
    summary="Submit underwriting decision",
)
async def submit_decision(
    request: Request, payload: UnderwritingDecisionRequest
) -> UnderwritingApplicationResponse:
    raise _stub(request)


@router.get(
    "/rules",
    response_model=StubResponse,
    summary="List underwriting rules",
)
async def list_rules(request: Request) -> StubResponse:
    raise _stub(request)


@router.post(
    "/rules/{rule_id}/test",
    response_model=StubResponse,
    summary="Test a rule against sample input",
)
async def test_rule(request: Request, rule_id: uuid.UUID, payload: dict) -> StubResponse:
    raise _stub(request)


# Mortgage sub-router
mortgage_router = APIRouter(prefix="/api/mortgage", tags=["mortgage"])


@mortgage_router.get("/applications", response_model=StubResponse, summary="List mortgage apps")
async def list_mortgage_apps(request: Request) -> StubResponse:
    raise _stub(request)


@mortgage_router.post("/upload", response_model=StubResponse, summary="Upload mortgage document")
async def upload_mortgage_document(request: Request) -> StubResponse:
    raise _stub(request)


@mortgage_router.post(
    "/analyze", response_model=StubResponse, summary="B-20 compliance analysis"
)
async def b20_analyze(request: Request, payload: dict) -> StubResponse:
    raise _stub(request)


@mortgage_router.post("/query", response_model=StubResponse, summary="Query mortgage knowledge base")
async def mortgage_query(request: Request, payload: dict) -> StubResponse:
    raise _stub(request)
