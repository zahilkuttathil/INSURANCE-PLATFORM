"""Actuarial ACA Sandbox endpoints."""
from __future__ import annotations

from fastapi import APIRouter, Request, Response
from pydantic import BaseModel, Field

from api.actuarial.cosmos_analytical import CosmosAnalyticalStore
from api.actuarial.ibnr import IBNRCalculator
from api.actuarial.severity import SeverityProjection
from api.actuarial.stress import StressTester
from api.cache.decorators import cached
from api.security.agent_only import agent_only

router = APIRouter(prefix="/api/actuarial", tags=["actuarial"])


class SeverityRequest(BaseModel):
    claim_ids: list[str] = Field(default_factory=list)
    simulation_runs: int = Field(default=10000, ge=100, le=100000)
    confidence_level: float = Field(default=0.95, ge=0.5, le=0.999)


class IBNRRequest(BaseModel):
    triangle: list[list[float | None]] | None = None
    claim_type: str = "medical_professional"


class StressRequest(BaseModel):
    scenarios: list[dict] = Field(default_factory=list)


@router.post("/severity-projection", summary="Run ACA Sandbox severity projection")
@agent_only()
async def severity_projection(request: Request, payload: SeverityRequest) -> dict:
    result = await SeverityProjection().run(payload.claim_ids, payload.simulation_runs, payload.confidence_level)
    return result.model_dump()


@router.post("/ibnr", summary="Calculate IBNR with chain ladder")
@agent_only()
async def ibnr(request: Request, payload: IBNRRequest) -> dict:
    triangle = payload.triangle or (await CosmosAnalyticalStore().get_loss_triangle(payload.claim_type)).triangle
    return IBNRCalculator().calculate(triangle).model_dump()


@router.post("/stress-test", summary="Run actuarial stress test")
@agent_only()
async def stress_test(request: Request, payload: StressRequest) -> dict:
    return StressTester().run(payload.scenarios).model_dump()


@router.get("/historical-triangle", summary="Return development triangle")
@cached(ttl=3600, key_fn=lambda claim_type="medical_professional", **_: f"actuarial:triangle:{claim_type}")
async def historical_triangle(response: Response, claim_type: str = "medical_professional") -> dict:
    triangle = await CosmosAnalyticalStore().get_loss_triangle(claim_type)
    return {"claim_type": triangle.claim_type, "accident_years": triangle.accident_years, "development_periods": triangle.development_periods, "triangle": triangle.triangle}
