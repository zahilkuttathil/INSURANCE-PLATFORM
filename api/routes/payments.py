"""Payment endpoints (Phase 1 stubs)."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, HTTPException, Query, Request, status

from api.schemas.common import StubResponse
from api.schemas.payment import PaymentCreateRequest, PaymentResponse
from api.security.agent_only import agent_only
from api.security.agent_types import AgentType

router = APIRouter(prefix="/api/payments", tags=["payments"])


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


@router.get("", response_model=list[PaymentResponse], summary="List payments")
async def list_payments(
    request: Request,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=500),
    status_filter: str | None = Query(default=None, alias="status"),
) -> list[PaymentResponse]:
    raise _stub(request)


@router.post(
    "",
    response_model=PaymentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create payment",
)
@agent_only(
    agent_types=[AgentType.COPILOT, AgentType.FOUNDRY],
    require_scopes=["payment:initiate"],
)
async def create_payment(request: Request, payload: PaymentCreateRequest) -> PaymentResponse:
    raise _stub(request)


@router.get("/{payment_id}", response_model=PaymentResponse, summary="Get payment")
async def get_payment(request: Request, payment_id: uuid.UUID) -> PaymentResponse:
    raise _stub(request)


@router.post(
    "/{payment_id}/confirm",
    response_model=PaymentResponse,
    summary="Confirm a payment",
)
async def confirm_payment(request: Request, payment_id: uuid.UUID) -> PaymentResponse:
    raise _stub(request)


@router.post(
    "/{payment_id}/reverse",
    response_model=PaymentResponse,
    summary="Reverse a payment",
)
async def reverse_payment(request: Request, payment_id: uuid.UUID) -> PaymentResponse:
    raise _stub(request)


@router.post(
    "/batch-submit",
    response_model=StubResponse,
    summary="Batch submit approved claims for payment",
)
async def batch_submit(request: Request, payload: dict) -> StubResponse:
    raise _stub(request)
