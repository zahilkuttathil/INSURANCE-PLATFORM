"""L&H Underwriting application."""

from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal
from typing import Optional

from sqlalchemy import Date, ForeignKey, Index, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from api.database.base import Base
from api.models._mixins import GUID, JSONType, TimestampMixin, UUIDPrimaryKeyMixin


class UnderwritingApplication(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "underwriting_applications"

    application_number: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    customer_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(), ForeignKey("customers.id", ondelete="SET NULL"), index=True
    )
    product_type: Mapped[str] = mapped_column(String(64), nullable=False, default="life")

    status: Mapped[str] = mapped_column(String(32), default="received", nullable=False)
    decision: Mapped[Optional[str]] = mapped_column(String(32))
    decision_reason: Mapped[Optional[str]] = mapped_column(String(512))

    requested_coverage: Mapped[Optional[Decimal]] = mapped_column(Numeric(18, 2))
    annual_premium: Mapped[Optional[Decimal]] = mapped_column(Numeric(18, 2))

    risk_class: Mapped[Optional[str]] = mapped_column(String(32))
    risk_score: Mapped[Optional[Decimal]] = mapped_column(Numeric(6, 2))

    application_date: Mapped[Optional[date]] = mapped_column(Date)
    decision_date: Mapped[Optional[date]] = mapped_column(Date)

    aps_summary: Mapped[Optional[dict]] = mapped_column(JSONType)
    medical_history: Mapped[Optional[dict]] = mapped_column(JSONType)
    requirements: Mapped[Optional[dict]] = mapped_column(JSONType)

    __table_args__ = (
        Index("ix_uw_status_product", "status", "product_type"),
    )
