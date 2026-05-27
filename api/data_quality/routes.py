"""Administrative data-quality endpoints."""
from __future__ import annotations
from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from api.data_quality.checks import run_all_checks
from api.routes.deps import get_db
from api.security.agent_only import agent_only
from api.security.agent_types import AgentType

router = APIRouter(prefix="/api/admin", tags=["admin"])

@router.post("/data-quality/run")
@agent_only(agent_types=[AgentType.COPILOT, AgentType.FOUNDRY], require_scopes=["admin"])
async def run_data_quality(request: Request, session: AsyncSession = Depends(get_db)) -> dict:
    return await run_all_checks(session)
