"""Claim line items: per-procedure / per-service detail."""

from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal
from typing import Optional

from sqlalchemy import Date, ForeignKey, Index, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from api.database.base import Base
from api.models._mixins import GUID, JSONType, TimestampMixin, UUIDPrimaryKeyMixin


class ClaimLineItem(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "claim_line_items"

    claim_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("claims.id", ondelete="CASCADE"), nullable=False, index=True
    )
    line_number: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    code_system: Mapped[Optional[str]] = mapped_column(String(32))  # CPT, CDT, ICD10, NDC...
    code: Mapped[Optional[str]] = mapped_column(String(32), index=True)
    description: Mapped[Optional[str]] = mapped_column(String(512))
    modifiers: Mapped[Optional[dict]] = mapped_column(JSONType)

    quantity: Mapped[Optional[Decimal]] = mapped_column(Numeric(10, 2))
    unit_price: Mapped[Optional[Decimal]] = mapped_column(Numeric(18, 2))
    billed_amount: Mapped[Optional[Decimal]] = mapped_column(Numeric(18, 2))
    allowed_amount: Mapped[Optional[Decimal]] = mapped_column(Numeric(18, 2))
    paid_amount: Mapped[Optional[Decimal]] = mapped_column(Numeric(18, 2))

    service_date: Mapped[Optional[date]] = mapped_column(Date)
    place_of_service: Mapped[Optional[str]] = mapped_column(String(8))

    __table_args__ = (
        Index("ix_claim_line_items_claim_line", "claim_id", "line_number", unique=True),
    )
