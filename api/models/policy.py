"""Insurance policy."""

from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal
from typing import Optional

from sqlalchemy import Date, ForeignKey, Index, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from api.database.base import Base
from api.models._mixins import GUID, JSONType, TimestampMixin, UUIDPrimaryKeyMixin


class Policy(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "policies"

    tenant_id: Mapped[str] = mapped_column(String(64), default="default", nullable=False, index=True)
    policy_number: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    customer_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(), ForeignKey("customers.id", ondelete="SET NULL"), index=True
    )
    domain: Mapped[str] = mapped_column(String(64), nullable=False, default="health")
    plan_type: Mapped[Optional[str]] = mapped_column(String(64))
    group_number: Mapped[Optional[str]] = mapped_column(String(64))
    status: Mapped[str] = mapped_column(String(32), default="active", nullable=False)

    effective_date: Mapped[Optional[date]] = mapped_column(Date)
    expiration_date: Mapped[Optional[date]] = mapped_column(Date)

    coverage_limit: Mapped[Optional[Decimal]] = mapped_column(Numeric(18, 2))
    deductible: Mapped[Optional[Decimal]] = mapped_column(Numeric(18, 2))
    copay: Mapped[Optional[Decimal]] = mapped_column(Numeric(18, 2))
    coinsurance: Mapped[Optional[Decimal]] = mapped_column(Numeric(5, 4))
    out_of_pocket_max: Mapped[Optional[Decimal]] = mapped_column(Numeric(18, 2))
    premium: Mapped[Optional[Decimal]] = mapped_column(Numeric(18, 2))

    coverage_details: Mapped[Optional[dict]] = mapped_column(JSONType)
    exclusions: Mapped[Optional[dict]] = mapped_column(JSONType)

    __table_args__ = (
        Index("ix_policies_tenant_domain_status", "tenant_id", "domain", "status"),
        Index("ix_policies_domain_status", "domain", "status"),
    )
