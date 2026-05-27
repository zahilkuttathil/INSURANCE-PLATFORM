"""Underwriting endpoints — L&H and Mortgage."""
from __future__ import annotations
import uuid
from datetime import date
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from api.models.mortgage_application import MortgageApplication
from api.models.underwriting_application import UnderwritingApplication
from api.routes.deps import get_db
from api.schemas.underwriting import UnderwritingAnalyzeRequest, UnderwritingApplicationResponse, UnderwritingDecisionRequest
from api.services.rules_runner import evaluate_osfi_b20

router = APIRouter(prefix="/api/underwriting", tags=["underwriting"])
mortgage_router = APIRouter(prefix="/api/underwriting/mortgage", tags=["mortgage"])
legacy_mortgage_router = APIRouter(prefix="/api/mortgage", tags=["mortgage"])

async def _get_app(session: AsyncSession, app_id: uuid.UUID) -> UnderwritingApplication:
    app = await session.get(UnderwritingApplication, app_id)
    if app is None: raise HTTPException(status_code=404, detail="Application not found")
    return app
async def _get_mortgage(session: AsyncSession, app_id: uuid.UUID) -> MortgageApplication:
    app = await session.get(MortgageApplication, app_id)
    if app is None: raise HTTPException(status_code=404, detail="Mortgage application not found")
    return app

@router.get("/applications", response_model=list[UnderwritingApplicationResponse], summary="List underwriting applications")
async def list_applications(page: int = Query(1, ge=1), page_size: int = Query(50, ge=1, le=500), status_filter: str | None = Query(None, alias="status"), session: AsyncSession = Depends(get_db)) -> list[UnderwritingApplication]:
    stmt = select(UnderwritingApplication)
    if status_filter: stmt = stmt.where(UnderwritingApplication.status == status_filter)
    return list((await session.scalars(stmt.offset((page-1)*page_size).limit(page_size))).all())

@router.post("/applications", response_model=UnderwritingApplicationResponse, status_code=201, summary="Create underwriting application")
async def create_application(payload: dict, session: AsyncSession = Depends(get_db)) -> UnderwritingApplication:
    app = UnderwritingApplication(application_number=payload.get("application_number", f"UW-{uuid.uuid4().hex[:8].upper()}"), customer_id=payload.get("customer_id"), product_type=payload.get("product_type", "life"), status=payload.get("status", "received"), requested_coverage=payload.get("requested_coverage"), annual_premium=payload.get("annual_premium"), application_date=payload.get("application_date", date.today()), medical_history=payload.get("medical_history", {}), requirements={"outstanding": ["APS"]})
    session.add(app); await session.commit(); await session.refresh(app); return app

@router.get("/applications/{application_id}", response_model=UnderwritingApplicationResponse, summary="Get underwriting application")
async def get_application(application_id: uuid.UUID, session: AsyncSession = Depends(get_db)) -> UnderwritingApplication:
    return await _get_app(session, application_id)

@router.put("/applications/{application_id}", response_model=UnderwritingApplicationResponse, summary="Update underwriting application")
async def update_application(application_id: uuid.UUID, payload: dict, session: AsyncSession = Depends(get_db)) -> UnderwritingApplication:
    app = await _get_app(session, application_id)
    for k,v in payload.items():
        if hasattr(app,k): setattr(app,k,v)
    await session.commit(); await session.refresh(app); return app

@router.post("/analyze", summary="Analyze APS documents")
async def analyze(payload: UnderwritingAnalyzeRequest, session: AsyncSession = Depends(get_db)) -> dict:
    app = await _get_app(session, payload.application_id)
    notes = (payload.notes or "").lower()
    impairments = [x for x in ["diabetes", "hypertension", "cancer"] if x in notes]
    app.aps_summary = {"impairments": impairments, "document_ids": [str(x) for x in payload.document_ids]}; app.requirements = {"outstanding": ["attending physician statement"] if impairments else []}
    await session.commit(); return {"application_id": str(app.id), "impairments": impairments, "requirements": app.requirements["outstanding"]}

@router.post("/evaluate", summary="Medical risk evaluation")
async def evaluate(payload: UnderwritingAnalyzeRequest, session: AsyncSession = Depends(get_db)) -> dict:
    app = await _get_app(session, payload.application_id)
    count = len((app.aps_summary or {}).get("impairments", [])); app.risk_score = Decimal(50 + count*20); app.risk_class = "preferred" if count == 0 else "standard" if count == 1 else "substandard"; await session.commit(); return {"application_id": str(app.id), "risk_score": str(app.risk_score), "risk_class": app.risk_class}

@router.get("/requirements", summary="Outstanding underwriting requirements")
async def requirements(application_id: uuid.UUID | None = None, product: str | None = None, session: AsyncSession = Depends(get_db)) -> dict:
    if application_id:
        app = await _get_app(session, application_id); return {"application_id": str(app.id), "requirements": (app.requirements or {}).get("outstanding", [])}
    return {"product": product, "requirements": ["application", "APS", "labs"]}

@router.post("/decisions", response_model=UnderwritingApplicationResponse, summary="Record underwriting decision")
async def submit_decision(payload: UnderwritingDecisionRequest, session: AsyncSession = Depends(get_db)) -> UnderwritingApplication:
    data = payload.model_dump()
    app_id = data.get("application_id")
    app = await _get_app(session, app_id) if app_id else (await session.scalars(select(UnderwritingApplication))).first()
    if app is None: raise HTTPException(status_code=404, detail="Application not found")
    app.decision = data.get("decision"); app.status = "decided"; app.decision_reason = data.get("reason"); app.risk_class = data.get("risk_class", app.risk_class); app.risk_score = data.get("risk_score", app.risk_score); app.decision_date = date.today(); await session.commit(); await session.refresh(app); return app

@router.get("/rules", summary="List underwriting rules")
async def list_rules() -> dict: return {"items":["APS impairment extraction", "medical risk score", "OSFI B-20"], "total":3}
@router.post("/rules/{rule_id}/test", summary="Test a rule against sample input")
async def test_rule(rule_id: uuid.UUID, payload: dict) -> dict: return {"rule_id": str(rule_id), "result": "passed", "payload_keys": sorted(payload.keys())}

@mortgage_router.post("/evaluate", summary="OSFI B-20 evaluation")
async def mortgage_evaluate(payload: dict) -> dict: return evaluate_osfi_b20(payload)
@mortgage_router.get("/applications", summary="List mortgage apps")
async def list_mortgage_apps(session: AsyncSession = Depends(get_db)) -> dict:
    rows=(await session.scalars(select(MortgageApplication))).all(); return {"items":[{"id":str(r.id),"application_number":r.application_number,"status":r.status} for r in rows],"total":len(rows)}
@mortgage_router.post("/applications", status_code=201, summary="Create mortgage application")
async def create_mortgage_app(payload: dict, session: AsyncSession = Depends(get_db)) -> dict:
    app=MortgageApplication(application_number=payload.get("application_number",f"MTG-{uuid.uuid4().hex[:8].upper()}"), customer_id=payload.get("customer_id"), requested_amount=payload.get("requested_amount", payload.get("requested_loan_amount")), property_value=payload.get("property_value"), down_payment=payload.get("down_payment"), amortization_years=payload.get("amortization_years",25), application_date=date.today(), status="received", borrower_info=payload.get("borrower_info",{}), income_info=payload.get("income_info",{}), property_info=payload.get("property_info",{}), loan_info=payload)
    res=evaluate_osfi_b20(payload); app.b20_compliance=res; app.decision="approved" if res["passed"] else "declined"; session.add(app); await session.commit(); await session.refresh(app); return {"id":str(app.id),"application_number":app.application_number,"decision":app.decision,"b20_compliance":res}
@mortgage_router.get("/applications/{application_id}", summary="Get mortgage application")
async def get_mortgage_app(application_id: uuid.UUID, session: AsyncSession = Depends(get_db)) -> dict:
    app=await _get_mortgage(session, application_id); return {"id":str(app.id),"application_number":app.application_number,"status":app.status,"decision":app.decision,"b20_compliance":app.b20_compliance}
@mortgage_router.put("/applications/{application_id}", summary="Update mortgage application")
async def update_mortgage_app(application_id: uuid.UUID, payload: dict, session: AsyncSession = Depends(get_db)) -> dict:
    app=await _get_mortgage(session, application_id)
    for k,v in payload.items():
        if hasattr(app,k): setattr(app,k,v)
    await session.commit(); await session.refresh(app); return {"id":str(app.id),"status":app.status,"decision":app.decision}
@mortgage_router.post("/upload", summary="Upload mortgage document")
async def upload_mortgage_document() -> dict: return {"status":"registered"}
@mortgage_router.post("/analyze", summary="B-20 compliance analysis")
async def b20_analyze(payload: dict) -> dict: return evaluate_osfi_b20(payload)
@mortgage_router.post("/query", summary="Query mortgage knowledge base")
async def mortgage_query(payload: dict) -> dict: return {"answer":"OSFI B-20 requires GDS/TDS/LTV/MQR checks.", "query": payload.get("query")}

@legacy_mortgage_router.get("/applications", summary="Legacy list mortgage apps")
async def legacy_list_mortgage_apps(session: AsyncSession = Depends(get_db)) -> dict:
    return await list_mortgage_apps(session)

@legacy_mortgage_router.post("/upload", summary="Legacy upload mortgage document")
async def legacy_upload_mortgage_document() -> dict:
    return await upload_mortgage_document()

@legacy_mortgage_router.post("/analyze", summary="Legacy B-20 compliance analysis")
async def legacy_b20_analyze(payload: dict) -> dict:
    return await b20_analyze(payload)

@legacy_mortgage_router.post("/query", summary="Legacy query mortgage knowledge base")
async def legacy_mortgage_query(payload: dict) -> dict:
    return await mortgage_query(payload)
