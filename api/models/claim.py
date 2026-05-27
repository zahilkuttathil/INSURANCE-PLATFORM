"""Claim header — covers all insurance domains."""

from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal
from typing import Optional

from sqlalchemy import Date, ForeignKey, Index, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from api.database.base import Base
from api.models._mixins import GUID, JSONType, TimestampMixin, UUIDPrimaryKeyMixin


class Claim(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "claims"

    tenant_id: Mapped[str] = mapped_column(String(64), default="default", nullable=False, index=True)
    claim_number: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    transaction_id: Mapped[Optional[str]] = mapped_column(String(64), index=True)
    domain: Mapped[str] = mapped_column(String(64), nullable=False, default="medical_professional")

    policy_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(), ForeignKey("policies.id", ondelete="SET NULL"), index=True
    )
    customer_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(), ForeignKey("customers.id", ondelete="SET NULL"), index=True
    )

    status: Mapped[str] = mapped_column(String(32), default="received", nullable=False)
    decision: Mapped[Optional[str]] = mapped_column(String(32))
    decision_reason: Mapped[Optional[str]] = mapped_column(String(512))
    confidence_score: Mapped[Optional[Decimal]] = mapped_column(Numeric(5, 4))

    claimed_amount: Mapped[Optional[Decimal]] = mapped_column(Numeric(18, 2))
    approved_amount: Mapped[Optional[Decimal]] = mapped_column(Numeric(18, 2))
    paid_amount: Mapped[Optional[Decimal]] = mapped_column(Numeric(18, 2))

    service_date: Mapped[Optional[date]] = mapped_column(Date)
    received_date: Mapped[Optional[date]] = mapped_column(Date)

    provider_name: Mapped[Optional[str]] = mapped_column(String(255))
    provider_npi: Mapped[Optional[str]] = mapped_column(String(20))

    raw_extract_snapshot: Mapped[Optional[dict]] = mapped_column(JSONType)
    metadata_: Mapped[Optional[dict]] = mapped_column("metadata", JSONType)

    __table_args__ = (
        Index("ix_claims_tenant_domain_status", "tenant_id", "domain", "status"),
        Index("ix_claims_domain_status", "domain", "status"),
        Index("ix_claims_received", "received_date"),
    )
