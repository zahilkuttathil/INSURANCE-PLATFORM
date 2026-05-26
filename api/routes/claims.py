"""Claims endpoints (Phase 1 stubs)."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, HTTPException, Query, Request, status

from api.schemas.claim import (
    ClaimCreateRequest,
    ClaimDecisionRequest,
    ClaimResponse,
    ClaimUpdateRequest,
)
from api.schemas.common import StubResponse
from api.schemas.payment import PaymentCreateRequest, PaymentResponse
from api.security.agent_only import agent_only
from api.security.agent_types import AgentType

router = APIRouter(prefix="/api/claims", tags=["claims"])


def _stub(request: Request, detail: str = "Endpoint stubbed for Phase 1") -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail={
            "error": "not_implemented",
            "detail": detail,
            "endpoint": request.url.path,
            "phase": "phase-1",
        },
    )


@router.get("", response_model=list[ClaimResponse], summary="List claims")
async def list_claims(
    request: Request,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=500),
    status_filter: str | None = Query(default=None, alias="status"),
    domain: str | None = Query(default=None),
) -> list[ClaimResponse]:
    raise _stub(request)


@router.post(
    "",
    response_model=ClaimResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create claim",
)
async def create_claim(request: Request, payload: ClaimCreateRequest) -> ClaimResponse:
    raise _stub(request)


@router.get("/search", response_model=list[ClaimResponse], summary="Search claims")
async def search_claims(
    request: Request,
    q: str = Query(..., min_length=1),
    domain: str | None = Query(default=None),
) -> list[ClaimResponse]:
    raise _stub(request)


@router.post("/batch-process", response_model=StubResponse, summary="Process claims in batch")
async def batch_process(request: Request, payload: dict) -> StubResponse:
    raise _stub(request)


@router.get("/{claim_id}", response_model=ClaimResponse, summary="Get claim by ID")
async def get_claim(request: Request, claim_id: uuid.UUID) -> ClaimResponse:
    raise _stub(request)


@router.put("/{claim_id}", response_model=ClaimResponse, summary="Update claim")
async def update_claim(
    request: Request, claim_id: uuid.UUID, payload: ClaimUpdateRequest
) -> ClaimResponse:
    raise _stub(request)


@router.post(
    "/{claim_id}/adjudicate",
    response_model=ClaimResponse,
    summary="Adjudicate claim (run rules)",
)
async def adjudicate_claim(request: Request, claim_id: uuid.UUID) -> ClaimResponse:
    raise _stub(request)


@router.post("/{claim_id}/approve", response_model=ClaimResponse, summary="Approve claim")
async def approve_claim(
    request: Request, claim_id: uuid.UUID, payload: ClaimDecisionRequest
) -> ClaimResponse:
    raise _stub(request)


@router.post("/{claim_id}/deny", response_model=ClaimResponse, summary="Deny claim")
async def deny_claim(
    request: Request, claim_id: uuid.UUID, payload: ClaimDecisionRequest
) -> ClaimResponse:
    raise _stub(request)


@router.post("/{claim_id}/reject", response_model=ClaimResponse, summary="Reject claim")
async def reject_claim(
    request: Request, claim_id: uuid.UUID, payload: ClaimDecisionRequest
) -> ClaimResponse:
    raise _stub(request)


@router.get("/{claim_id}/history", response_model=StubResponse, summary="Claim audit trail")
async def claim_history(request: Request, claim_id: uuid.UUID) -> StubResponse:
    raise _stub(request)


@router.get("/{claim_id}/documents", response_model=StubResponse, summary="List claim documents")
async def list_documents(request: Request, claim_id: uuid.UUID) -> StubResponse:
    raise _stub(request)


@router.post("/{claim_id}/documents", response_model=StubResponse, summary="Upload claim document")
async def upload_document(request: Request, claim_id: uuid.UUID) -> StubResponse:
    raise _stub(request)


@router.get(
    "/{claim_id}/rule-executions",
    response_model=StubResponse,
    summary="Get rule execution log",
)
async def get_rule_executions(request: Request, claim_id: uuid.UUID) -> StubResponse:
    raise _stub(request)


@router.post(
    "/{claim_id}/payment",
    response_model=PaymentResponse,
    summary="Initiate payment for approved claim (agent-only)",
)
@agent_only(
    agent_types=[AgentType.COPILOT, AgentType.FOUNDRY],
    require_scopes=["payment:initiate"],
)
async def initiate_payment(
    request: Request, claim_id: uuid.UUID, payload: PaymentCreateRequest
) -> PaymentResponse:
    raise _stub(request)
