"""Data-integrity checks."""
from __future__ import annotations

from datetime import date
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from api.models.claim import Claim
from api.models.claim_line_item import ClaimLineItem
from api.models.rule_execution import RuleExecution

async def run_all_checks(session: AsyncSession) -> dict:
    orphaned = (await session.scalars(select(ClaimLineItem).outerjoin(Claim, ClaimLineItem.claim_id == Claim.id).where(Claim.id.is_(None)))).all()
    negative_claims = (await session.scalars(select(Claim).where((Claim.claimed_amount < 0) | (Claim.approved_amount < 0) | (Claim.paid_amount < 0)))).all()
    negative_lines = (await session.scalars(select(ClaimLineItem).where((ClaimLineItem.billed_amount < 0) | (ClaimLineItem.allowed_amount < 0) | (ClaimLineItem.paid_amount < 0)))).all()
    future_claims = (await session.scalars(select(Claim).where(Claim.service_date > date.today()))).all()
    decided_without_rules = (await session.scalars(select(Claim).outerjoin(RuleExecution, RuleExecution.claim_id == Claim.id).where(Claim.decision.is_not(None)).group_by(Claim.id).having(func.count(RuleExecution.id) == 0))).all()
    checks = {
        "orphaned_line_items": [str(x.id) for x in orphaned],
        "negative_amounts": [str(x.id) for x in list(negative_claims) + list(negative_lines)],
        "future_dated_claims": [str(x.id) for x in future_claims],
        "decision_without_rule_execution": [str(x.id) for x in decided_without_rules],
    }
    return {"status": "passed" if not any(checks.values()) else "failed", "checks": checks, "issue_count": sum(len(v) for v in checks.values())}
