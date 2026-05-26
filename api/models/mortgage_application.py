"""Mortgage underwriting application (OSFI B-20)."""

from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal
from typing import Optional

from sqlalchemy import Date, ForeignKey, Index, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from api.database.base import Base
from api.models._mixins import GUID, JSONType, TimestampMixin, UUIDPrimaryKeyMixin


class MortgageApplication(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "mortgage_applications"

    application_number: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    customer_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(), ForeignKey("customers.id", ondelete="SET NULL"), index=True
    )

    status: Mapped[str] = mapped_column(String(32), default="received", nullable=False)
    decision: Mapped[Optional[str]] = mapped_column(String(32))

    requested_amount: Mapped[Optional[Decimal]] = mapped_column(Numeric(18, 2))
    property_value: Mapped[Optional[Decimal]] = mapped_column(Numeric(18, 2))
    down_payment: Mapped[Optional[Decimal]] = mapped_column(Numeric(18, 2))
    amortization_years: Mapped[Optional[int]] = mapped_column()

    gross_debt_service: Mapped[Optional[Decimal]] = mapped_column(Numeric(7, 4))
    total_debt_service: Mapped[Optional[Decimal]] = mapped_column(Numeric(7, 4))
    loan_to_value: Mapped[Optional[Decimal]] = mapped_column(Numeric(7, 4))
    stress_test_rate: Mapped[Optional[Decimal]] = mapped_column(Numeric(7, 4))

    application_date: Mapped[Optional[date]] = mapped_column(Date)
    decision_date: Mapped[Optional[date]] = mapped_column(Date)

    borrower_info: Mapped[Optional[dict]] = mapped_column(JSONType)
    income_info: Mapped[Optional[dict]] = mapped_column(JSONType)
    property_info: Mapped[Optional[dict]] = mapped_column(JSONType)
    loan_info: Mapped[Optional[dict]] = mapped_column(JSONType)
    b20_compliance: Mapped[Optional[dict]] = mapped_column(JSONType)

    __table_args__ = (
        Index("ix_mortgage_status", "status"),
    )
