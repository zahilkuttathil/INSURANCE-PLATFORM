"""Mortgage Application - OSFI B-20 underwriting model.

Reference: OSFI Guideline B-20 'Residential Mortgage Underwriting
Practices and Procedures'. GDS ≤ 39%, TDS ≤ 44%, LTV ≤ 80%
(conventional) / ≤ 95% (high-ratio / insured), MQR floor 5.25%.

Document expectations: T4 slip, recent paystub, employment letter.
"""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from .common import Address, Money, Person


class EmploymentType(str, Enum):
    FULL_TIME = "full_time"
    PART_TIME = "part_time"
    SELF_EMPLOYED = "self_employed"
    CONTRACT = "contract"
    RETIRED = "retired"
    UNEMPLOYED = "unemployed"


class MortgageProductType(str, Enum):
    CONVENTIONAL = "conventional"  # LTV ≤ 80%
    INSURED = "insured"             # CMHC/Sagen/Canada Guaranty; LTV up to 95%


class IncomeDocument(BaseModel):
    """One supporting income document (T4, paystub, employment letter)."""

    model_config = ConfigDict(str_strip_whitespace=True)

    doc_type: str = Field(..., description="t4 | paystub | employment_letter")
    employer_name: str
    annual_gross_income: Money
    issued_date: Optional[date] = None
    document_uri: Optional[str] = None

    @field_validator("doc_type")
    @classmethod
    def _doctype(cls, v: str) -> str:
        allowed = {"t4", "paystub", "employment_letter"}
        if v not in allowed:
            raise ValueError(f"doc_type must be one of {allowed}")
        return v


class MortgageApplication(BaseModel):
    """OSFI B-20 mortgage application."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    application_id: str
    applicant: Person
    co_applicant: Optional[Person] = None
    employment_type: EmploymentType
    income_documents: List[IncomeDocument] = Field(..., min_length=1)
    annual_gross_income: Money
    monthly_housing_costs: Money = Field(..., description="P+I+T+H (heat)")
    monthly_other_debt: Money = Field(..., description="Other recurring obligations")

    property_address: Address
    property_value: Money
    purchase_price: Money
    down_payment: Money
    requested_loan_amount: Money
    amortization_years: int = Field(..., ge=1, le=30)
    contract_rate_pct: Decimal = Field(..., ge=Decimal("0"))
    mqr_rate_pct: Decimal = Field(
        default=Decimal("5.25"),
        description="OSFI B-20 minimum qualifying rate floor (currently 5.25%)",
    )
    product_type: MortgageProductType = MortgageProductType.CONVENTIONAL

    @field_validator("contract_rate_pct", "mqr_rate_pct", mode="before")
    @classmethod
    def _decimalize(cls, v):
        if isinstance(v, float):
            return Decimal(str(v))
        return v
