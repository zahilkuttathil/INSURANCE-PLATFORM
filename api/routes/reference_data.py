"""Reference-data endpoints (CPT, CDT, ICD-10, NDC, HCPCS, revenue codes, ...)."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query, Request, status

from api.schemas.common import StubResponse
from api.schemas.reference_code import ReferenceCodeResponse

router = APIRouter(prefix="/api/reference-data", tags=["reference-data"])

ALLOWED_SYSTEMS = {
    "cpt",
    "cdt",
    "hcpcs",
    "icd10_cm",
    "icd10_pcs",
    "life_claim_icd10",
    "ndc",
    "revenue",
    "ncpdp",
}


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


@router.get("", response_model=StubResponse, summary="List reference code systems")
async def list_systems(request: Request) -> StubResponse:
    raise _stub(request)


@router.get(
    "/{system}",
    response_model=list[ReferenceCodeResponse],
    summary="List codes for a system",
)
async def list_codes(
    request: Request,
    system: str,
    q: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=100, ge=1, le=1000),
) -> list[ReferenceCodeResponse]:
    if system.lower() not in ALLOWED_SYSTEMS:
        raise HTTPException(
            status_code=404,
            detail={"error": "not_found", "detail": f"Unknown code system '{system}'"},
        )
    raise _stub(request)


@router.get(
    "/{system}/{code}",
    response_model=ReferenceCodeResponse,
    summary="Get a single reference code",
)
async def get_code(request: Request, system: str, code: str) -> ReferenceCodeResponse:
    if system.lower() not in ALLOWED_SYSTEMS:
        raise HTTPException(
            status_code=404,
            detail={"error": "not_found", "detail": f"Unknown code system '{system}'"},
        )
    raise _stub(request)
