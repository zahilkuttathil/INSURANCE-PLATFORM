"""payment tool: calculate and initiate payment for an approved claim."""
from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from typing import Any, Dict
from uuid import uuid4

from domain.rules.payment.coinsurance import CoinsuranceRule
from domain.rules.payment.deductible import DeductibleRule
from domain.rules.payment.oop_max import OutOfPocketMaxRule
from mcp.registry import Tool
from mcp.tools._domain_data import amount_for_claim, synthesize_claim

INPUT_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "claim_id": {"type": "string"},
        "amount": {"type": "number", "minimum": 0},
        "reason": {"type": "string"},
        "annual_deductible": {"type": "number", "minimum": 0, "default": 500},
        "ytd_deductible_met": {"type": "number", "minimum": 0, "default": 0},
        "member_coinsurance_pct": {"type": "number", "minimum": 0, "maximum": 1, "default": 0.2},
        "oop_max": {"type": "number", "minimum": 0, "default": 5000},
        "ytd_oop": {"type": "number", "minimum": 0, "default": 0},
    },
    "required": ["claim_id"],
    "additionalProperties": False,
}

OUTPUT_SCHEMA: Dict[str, Any] = {"type": "object", "properties": {"payment_id": {"type": "string"}, "claim_id": {"type": "string"}, "amount": {"type": "number"}, "status": {"type": "string"}, "breakdown": {"type": "object"}}, "required": ["payment_id", "claim_id", "amount", "status"]}


def _money(value: Any) -> Decimal:
    return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


async def _invoke(args: Dict[str, Any]) -> Dict[str, Any]:
    billed = _money(amount_for_claim(args))
    claim = synthesize_claim({"claim_id": args["claim_id"], "domain": args.get("domain", "medical_professional"), "amount": float(billed)})
    annual_deductible = _money(args.get("annual_deductible", 500))
    ytd_deductible_met = _money(args.get("ytd_deductible_met", 0))
    coins_pct = Decimal(str(args.get("member_coinsurance_pct", 0.2)))
    oop_max = _money(args.get("oop_max", 5000))
    ytd_oop = _money(args.get("ytd_oop", 0))

    deductible_result = DeductibleRule(annual_deductible, ytd_deductible_met).evaluate(claim)
    coinsurance_result = CoinsuranceRule(coins_pct).evaluate(claim)
    oop_result = OutOfPocketMaxRule(oop_max, ytd_oop).evaluate(claim)

    deductible_applied = _money(deductible_result.metadata["deductible_applied"])
    eligible_after_deductible = max(Decimal("0.00"), billed - deductible_applied)
    member_coinsurance = (eligible_after_deductible * coins_pct).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    member_before_cap = deductible_applied + member_coinsurance
    remaining_oop = max(Decimal("0.00"), oop_max - ytd_oop)
    member_responsibility = min(member_before_cap, remaining_oop)
    amount = max(Decimal("0.00"), billed - member_responsibility).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    return {
        "payment_id": f"PAY-{uuid4()}",
        "claim_id": args["claim_id"],
        "amount": float(amount),
        "status": "initiated",
        "reason": args.get("reason", ""),
        "breakdown": {
            "billed_amount": float(billed),
            "deductible_applied": float(deductible_applied),
            "eligible_after_deductible": float(eligible_after_deductible),
            "member_coinsurance": float(member_coinsurance),
            "member_responsibility": float(member_responsibility),
            "plan_payment": float(amount),
            "rule_citations": [deductible_result.rule_id, coinsurance_result.rule_id, oop_result.rule_id],
            "rule_metadata": {"deductible": deductible_result.metadata, "coinsurance": coinsurance_result.metadata, "oop_max": oop_result.metadata},
        },
    }

tool = Tool("payment", "[AGENT-ONLY] Calculate deductible/coinsurance/OOP and initiate payment.", INPUT_SCHEMA, OUTPUT_SCHEMA, _invoke, agent_only=True)
