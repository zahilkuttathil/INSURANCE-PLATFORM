"""OSFI Guideline B-20 mortgage underwriting rule.

Reference: Office of the Superintendent of Financial Institutions
(Canada) — Guideline B-20 'Residential Mortgage Underwriting Practices
and Procedures'.

Hard limits enforced here:
    * GDS (Gross Debt Service)      ≤ 39 %
    * TDS (Total Debt Service)      ≤ 44 %
    * LTV (Loan-to-Value)           ≤ 80 % for conventional,
                                    ≤ 95 % for high-ratio / insured
    * Qualifying rate (stress test) must be the greater of the
      contract rate + 2 % or the MQR floor (5.25 % as of 2021-06).
"""
from __future__ import annotations

from decimal import Decimal
from typing import Any

from ..base import Decision, Rule, RuleCategory, RuleResult


GDS_LIMIT = Decimal("0.39")
TDS_LIMIT = Decimal("0.44")
LTV_CONVENTIONAL = Decimal("0.80")
LTV_INSURED = Decimal("0.95")


def _payment(principal: Decimal, annual_rate_pct: Decimal, amort_years: int) -> Decimal:
    """Standard amortizing monthly payment."""
    if annual_rate_pct == 0:
        return principal / Decimal(amort_years * 12)
    r = annual_rate_pct / Decimal("100") / Decimal("12")
    n = amort_years * 12
    factor = (Decimal(1) + r) ** n
    return principal * r * factor / (factor - Decimal(1))


class OSFIB20Rule(Rule):
    """Apply GDS/TDS/LTV/MQR limits to a `MortgageApplication`.

    Source: OSFI Guideline B-20 Residential Mortgage Underwriting Practices and Procedures.
    """

    rule_id = "OSFI-B20-001"
    category = RuleCategory.COMPLIANCE
    priority = 5
    hard_deny = True

    def applies_to(self, app: Any) -> bool:
        return hasattr(app, "requested_loan_amount") and hasattr(app, "amortization_years")

    def evaluate(self, app: Any) -> RuleResult:
        gross_monthly = Decimal(app.annual_gross_income.amount) / Decimal(12)
        if gross_monthly <= 0:
            return RuleResult(
                Decision.DENY, "Zero or negative gross income",
                self.rule_id, self.category,
            )

        # Stress-test qualifying rate: max(contract+2%, MQR floor)
        qualifying_rate = max(app.contract_rate_pct + Decimal("2"), app.mqr_rate_pct)
        stressed_payment = _payment(
            Decimal(app.requested_loan_amount.amount),
            qualifying_rate,
            app.amortization_years,
        )

        housing = Decimal(app.monthly_housing_costs.amount) + stressed_payment
        other = Decimal(app.monthly_other_debt.amount)

        gds = (housing / gross_monthly).quantize(Decimal("0.0001"))
        tds = ((housing + other) / gross_monthly).quantize(Decimal("0.0001"))
        ltv = (Decimal(app.requested_loan_amount.amount) / Decimal(app.property_value.amount)).quantize(
            Decimal("0.0001")
        )

        ltv_limit = LTV_INSURED if getattr(app, "product_type", None) and app.product_type.value == "insured" else LTV_CONVENTIONAL

        violations = []
        if gds > GDS_LIMIT:
            violations.append(f"GDS {gds:.4f} > {GDS_LIMIT}")
        if tds > TDS_LIMIT:
            violations.append(f"TDS {tds:.4f} > {TDS_LIMIT}")
        if ltv > ltv_limit:
            violations.append(f"LTV {ltv:.4f} > {ltv_limit}")

        meta = {
            "gds": str(gds),
            "tds": str(tds),
            "ltv": str(ltv),
            "qualifying_rate_pct": str(qualifying_rate),
            "stressed_monthly_payment": str(stressed_payment.quantize(Decimal('0.01'))),
        }
        if violations:
            return RuleResult(
                Decision.DENY,
                "OSFI B-20 limits exceeded: " + "; ".join(violations),
                self.rule_id, self.category, metadata=meta,
            )
        return RuleResult(
            Decision.ALLOW,
            "OSFI B-20 GDS/TDS/LTV/MQR within limits",
            self.rule_id, self.category, metadata=meta,
        )
