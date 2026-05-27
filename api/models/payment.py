"""Payment record (settlement)."""

from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, Index, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from api.database.base import Base
from api.models._mixins import GUID, JSONType, TimestampMixin, UUIDPrimaryKeyMixin


class Payment(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "payments"

    tenant_id: Mapped[str] = mapped_column(String(64), default="default", nullable=False, index=True)
    claim_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("claims.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    transaction_id: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    claim_number: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    domain: Mapped[str] = mapped_column(String(64), nullable=False)

    amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="USD", nullable=False)
    method: Mapped[Optional[str]] = mapped_column(String(32))  # ach, check, wire, card
    status: Mapped[str] = mapped_column(String(32), default="pending", nullable=False)

    initiated_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    confirmed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    reversed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    payload: Mapped[Optional[dict]] = mapped_column(JSONType)
    export_path: Mapped[Optional[str]] = mapped_column(String(1024))

    __table_args__ = (
        Index("ix_payments_tenant_status_domain", "tenant_id", "status", "domain"),
        Index("ix_payments_status_domain", "status", "domain"),
    )
