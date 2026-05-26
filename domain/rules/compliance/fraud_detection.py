"""Fraud/waste/abuse indicator rule."""
from __future__ import annotations

from decimal import Decimal
from typing import Any

from ..base import Decision, Rule, RuleCategory, RuleResult
from ..utils import code, get_value, lines


class FraudIndicatorRule(Rule):
    """Flag upcoding, unbundling, and impossible-day billing patterns.

    Source: CMS Program Integrity Manual fraud/waste/abuse concepts and OIG work-plan
    risk areas including upcoding, unbundling, and medically impossible services.
    """

    rule_id = "COMP-FWA-001"
    category = RuleCategory.FRAUD
    priority = 12

    def evaluate(self, claim: Any) -> RuleResult:
        indicators: list[str] = []
        codes = [code(line) for line in lines(claim)]
        diagnoses = set(get_value(claim, "diagnosis_codes", []) or [])
        if "99215" in codes and diagnoses.intersection({"Z00.00", "J00"}):
            indicators.append("possible upcoding: high-level E/M with low-acuity diagnosis")
        if {"11042", "97597"}.issubset(set(codes)):
            indicators.append("possible unbundling: debridement pair")
        units_by_day: dict[str, Decimal] = {}
        for line in lines(claim):
            day = str(get_value(line, "service_date", ""))[:10]
            units_by_day[day] = units_by_day.get(day, Decimal("0")) + Decimal(str(get_value(line, "units", 1)))
        if any(units > 24 for units in units_by_day.values()):
            indicators.append("impossible-day pattern: more than 24 units in one day")
        if indicators:
            return RuleResult(Decision.NEEDS_REVIEW, "; ".join(indicators), self.rule_id, self.category, metadata={"indicators": indicators})
        return RuleResult(Decision.ALLOW, "No fraud indicators detected", self.rule_id, self.category)
