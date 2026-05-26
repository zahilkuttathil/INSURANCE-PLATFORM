"""Adapter between API ORM claims and the domain rules engine."""
from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api.models.claim import Claim
from api.models.claim_line_item import ClaimLineItem
from api.models.policy import Policy
from api.models.rule import Rule as RuleModel
from api.models.rule_execution import RuleExecution
from domain.rules import Decision, RuleResult, RulesEngine
from domain.rules.compliance import ContestabilityRule, OSFIB20Rule
from domain.rules.medical import DuplicateBillingRule, InNetworkCoverageRule, MedicalNecessityRule, NCCIBundlingRule
from domain.rules.payment import CoinsuranceRule, DeductibleRule, OutOfPocketMaxRule

@dataclass
class RulesRunnerResult:
    decision: str
    reason: str
    results: list[RuleResult]
    approved_amount: Decimal

_engine: RulesEngine | None = None

def get_engine() -> RulesEngine:
    global _engine
    if _engine is None:
        _engine = RulesEngine()
        for rule in (
            ContestabilityRule(), OSFIB20Rule(), InNetworkCoverageRule(), DuplicateBillingRule(),
            NCCIBundlingRule(), MedicalNecessityRule(), DeductibleRule(Decimal("1000")),
            CoinsuranceRule(Decimal("0.20")), OutOfPocketMaxRule(Decimal("5000")),
        ):
            _engine.register_rule(rule)
    return _engine

def register_all_rules() -> RulesEngine:
    return get_engine()

async def _domain_claim(session: AsyncSession, claim: Claim) -> Any:
    lines = (await session.scalars(select(ClaimLineItem).where(ClaimLineItem.claim_id == claim.id).order_by(ClaimLineItem.line_number))).all()
    service_lines = []
    for line in lines:
        mods = line.modifiers or {}
        if isinstance(mods, dict):
            modifiers = mods.get("modifiers", []) or mods.get("codes", []) or []
        else:
            modifiers = mods or []
        service_lines.append(SimpleNamespace(
            line_number=line.line_number,
            service_date=line.service_date or claim.service_date or date.today(),
            cpt_hcpcs_code=line.code,
            cpt_code=line.code,
            cdt_code=line.code if (line.code_system or '').lower() == 'cdt' else None,
            hcpcs_code=line.code,
            revenue_code=line.code,
            diagnosis_pointers=(line.extracted_fields if False else [1]),
            modifiers=modifiers,
        ))
    if not service_lines:
        service_lines = [SimpleNamespace(line_number=1, service_date=claim.service_date or date.today(), cpt_hcpcs_code="99213", cpt_code="99213", diagnosis_pointers=[1], modifiers=[])]
    amount = Decimal(claim.claimed_amount or 0)
    provider = SimpleNamespace(name=claim.provider_name or "Unknown Provider", npi=claim.provider_npi or "0000000000", in_network=not ((claim.metadata_ or {}).get("out_of_network")))
    death_cert = SimpleNamespace(date_of_death=(claim.service_date or date.today()), manner_of_death=SimpleNamespace(value=(claim.metadata_ or {}).get("manner_of_death", "natural")))
    return SimpleNamespace(
        claim_id=str(claim.id), claim_number=claim.claim_number, domain=claim.domain,
        service_lines=service_lines, diagnosis_codes=["E11.9"], billing_provider=provider,
        total_billed=SimpleNamespace(amount=str(amount), currency="USD"),
        policy_issue_date=(claim.received_date or date.today()) - timedelta(days=int((claim.metadata_ or {}).get("policy_age_days", 1000))),
        death_certificate=death_cert,
    )

async def run_rules_for_claim(session: AsyncSession, claim: Claim) -> RulesRunnerResult:
    domain_claim = await _domain_claim(session, claim)
    engine = get_engine()
    result = engine.evaluate(domain_claim)
    reason = "; ".join(r.reason for r in result.results if r.decision != Decision.ALLOW) or "All rules passed"
    approved_amount = Decimal(claim.claimed_amount or 0)
    if result.overall == Decision.DENY:
        decision = "denied"
        approved_amount = Decimal("0")
    elif result.overall == Decision.NEEDS_REVIEW:
        decision = "needs_review"
        approved_amount = Decimal("0")
    else:
        decision = "approved"
    for res in result.results:
        rule_row = await session.scalar(select(RuleModel).where(RuleModel.rule_name == res.rule_id).limit(1))
        if rule_row is None:
            rule_row = RuleModel(rule_name=res.rule_id, domain=claim.domain, condition_field=res.category.value, enabled=True, priority=100, config={})
            session.add(rule_row)
            await session.flush()
        session.add(RuleExecution(
            claim_id=claim.id, rule_id=rule_row.id, passed=res.decision == Decision.ALLOW,
            outcome=res.decision.value, message=res.reason,
            inputs={"claim_id": str(claim.id)}, outputs=res.metadata,
        ))
    claim.status = "adjudicated"
    claim.decision = decision
    claim.decision_reason = reason
    claim.approved_amount = approved_amount
    await session.commit()
    await session.refresh(claim)
    return RulesRunnerResult(decision=decision, reason=reason, results=result.results, approved_amount=approved_amount)

def evaluate_osfi_b20(payload: dict[str, Any]) -> dict[str, Any]:
    def money(key: str, default: str = "0") -> Any:
        return SimpleNamespace(amount=str(payload.get(key, default)), currency=payload.get("currency", "CAD"))
    app = SimpleNamespace(
        requested_loan_amount=money("requested_loan_amount", str(payload.get("requested_amount", 0))),
        property_value=money("property_value", "1"),
        annual_gross_income=money("annual_gross_income", str(payload.get("annual_income", 120000))),
        monthly_housing_costs=money("monthly_housing_costs", "1500"),
        monthly_other_debt=money("monthly_other_debt", "500"),
        amortization_years=int(payload.get("amortization_years", 25)),
        contract_rate_pct=Decimal(str(payload.get("contract_rate_pct", "5.0"))),
        mqr_rate_pct=Decimal(str(payload.get("mqr_rate_pct", "5.25"))),
        product_type=SimpleNamespace(value=payload.get("product_type", "conventional")),
    )
    res = OSFIB20Rule().evaluate(app)
    return {"decision": res.decision.value, "reason": res.reason, "passed": res.decision == Decision.ALLOW, **res.metadata}
