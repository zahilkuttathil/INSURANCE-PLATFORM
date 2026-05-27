"""Reference-data endpoints."""
from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from api.cache.decorators import cached
from api.models.reference_code import ReferenceCode
from api.models.rule import Rule
from api.routes.deps import get_db
from api.schemas.reference_code import ReferenceCodeResponse
from domain.validation.cpt_validator import is_valid_cpt_hcpcs
from domain.validation.icd10_validator import is_valid_icd10_cm, is_valid_icd10_pcs
from domain.validation.ndc_validator import is_valid_ndc, normalize_ndc

router = APIRouter(prefix="/api/reference-data", tags=["reference-data"])
ALLOWED_SYSTEMS = {"cpt","cdt","hcpcs","icd10","icd10_cm","icd10_pcs","life_claim_icd10","ndc","revenue","ncpdp"}

def _ensure(system: str) -> str:
    s = system.lower()
    if s not in ALLOWED_SYSTEMS: raise HTTPException(status_code=404, detail={"error":"not_found","detail":f"Unknown code system '{system}'"})
    return s

@router.get("", summary="List reference code systems")
@cached(ttl=3600)
async def list_systems(response: Response) -> dict:
    return {"systems": sorted(ALLOWED_SYSTEMS)}

@router.get("/icd10/{code}", summary="Validate ICD-10 code")
@cached(ttl=3600, key_fn=lambda code, **_: f"ref:icd10:{code.upper()}")
async def icd10(code: str, response: Response, session: AsyncSession = Depends(get_db)) -> dict:
    valid = is_valid_icd10_cm(code) or is_valid_icd10_pcs(code)
    row = await session.scalar(select(ReferenceCode).where(ReferenceCode.code_system.in_(["icd10","icd10_cm","icd10_pcs"]), ReferenceCode.code == code.upper()).limit(1))
    return {"code": code.upper(), "valid": valid, "description": row.short_description if row else ("Valid ICD-10 code" if valid else None)}

@router.get("/cpt/{code}", summary="Validate CPT code")
@cached(ttl=3600, key_fn=lambda code, **_: f"ref:cpt:{code.upper()}")
async def cpt(code: str, response: Response, session: AsyncSession = Depends(get_db)) -> dict:
    valid = is_valid_cpt_hcpcs(code)
    row = await session.scalar(select(ReferenceCode).where(ReferenceCode.code_system == "cpt", ReferenceCode.code == code.upper()).limit(1))
    return {"code": code.upper(), "valid": valid, "description": row.short_description if row else ("Valid CPT/HCPCS code" if valid else None)}

@router.get("/ndc/{code}", summary="Validate NDC code")
@cached(ttl=3600, key_fn=lambda code, **_: f"ref:ndc:{code}")
async def ndc(code: str, response: Response) -> dict:
    return {"code": code, "valid": is_valid_ndc(code), "normalized": normalize_ndc(code)}

@router.get("/codes", response_model=list[ReferenceCodeResponse], summary="Browse reference codes")
@cached(ttl=3600, key_fn=lambda code_system=None, page=1, page_size=100, **_: f"ref:codes:{code_system}:{page}:{page_size}")
async def browse_codes(response: Response, code_system: str | None = None, page: int = Query(1, ge=1), page_size: int = Query(100, ge=1, le=1000), session: AsyncSession = Depends(get_db)) -> list[ReferenceCode]:
    stmt = select(ReferenceCode)
    if code_system: stmt = stmt.where(ReferenceCode.code_system == _ensure(code_system))
    return list((await session.scalars(stmt.offset((page-1)*page_size).limit(page_size))).all())

@router.get("/rules", summary="List active business rules")
@cached(ttl=3600)
async def rules(response: Response, session: AsyncSession = Depends(get_db)) -> dict:
    rows = (await session.scalars(select(Rule).where(Rule.enabled == True))).all()  # noqa: E712
    return {"items": [{"id": str(r.id), "rule_name": r.rule_name, "domain": r.domain, "description": r.description} for r in rows], "total": len(rows)}

@router.get("/{system}", response_model=list[ReferenceCodeResponse], summary="List codes for a system")
@cached(ttl=3600, key_fn=lambda system, q=None, page=1, page_size=100, **_: f"ref:system:{system}:{q}:{page}:{page_size}")
async def list_codes(system: str, response: Response, q: str | None = Query(None), page: int = Query(1, ge=1), page_size: int = Query(100, ge=1, le=1000), session: AsyncSession = Depends(get_db)) -> list[ReferenceCode]:
    s = _ensure(system); stmt = select(ReferenceCode).where(ReferenceCode.code_system == s)
    if q: stmt = stmt.where(ReferenceCode.code.ilike(f"%{q}%"))
    return list((await session.scalars(stmt.offset((page-1)*page_size).limit(page_size))).all())

@router.get("/{system}/{code}", response_model=ReferenceCodeResponse, summary="Get a single reference code")
@cached(ttl=3600, key_fn=lambda system, code, **_: f"ref:code:{system}:{code.upper()}")
async def get_code(system: str, code: str, response: Response, session: AsyncSession = Depends(get_db)) -> ReferenceCode:
    s = _ensure(system); row = await session.scalar(select(ReferenceCode).where(ReferenceCode.code_system == s, ReferenceCode.code == code.upper()).limit(1))
    if row is None: raise HTTPException(status_code=404, detail={"error":"not_found","detail":"Code not found"})
    return row
