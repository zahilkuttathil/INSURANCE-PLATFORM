"""Business rules definition (one logical table across all domains)."""

from __future__ import annotations

from decimal import Decimal
from typing import Optional

from sqlalchemy import Boolean, Index, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from api.database.base import Base
from api.models._mixins import JSONType, TimestampMixin, UUIDPrimaryKeyMixin


class Rule(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "rules"

    rule_name: Mapped[str] = mapped_column(String(255), nullable=False)
    domain: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    condition_field: Mapped[Optional[str]] = mapped_column(String(120))
    operator: Mapped[Optional[str]] = mapped_column(String(16))
    threshold_value: Mapped[Optional[Decimal]] = mapped_column(Numeric(18, 4))
    threshold_text: Mapped[Optional[str]] = mapped_column(String(255))
    action: Mapped[Optional[str]] = mapped_column(String(64))
    severity: Mapped[Optional[str]] = mapped_column(String(32))
    description: Mapped[Optional[str]] = mapped_column(Text)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    priority: Mapped[int] = mapped_column(Integer, default=100, nullable=False)
    config: Mapped[Optional[dict]] = mapped_column(JSONType)

    __table_args__ = (
        Index("ix_rules_domain_enabled", "domain", "enabled"),
    )
