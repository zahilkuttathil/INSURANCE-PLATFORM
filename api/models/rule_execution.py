"""Rule execution audit trail."""

from __future__ import annotations

import uuid
from typing import Optional

from sqlalchemy import Boolean, ForeignKey, Index, String
from sqlalchemy.orm import Mapped, mapped_column

from api.database.base import Base
from api.models._mixins import GUID, JSONType, TimestampMixin, UUIDPrimaryKeyMixin


class RuleExecution(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "rule_executions"

    claim_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("claims.id", ondelete="CASCADE"), nullable=False, index=True
    )
    rule_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("rules.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    passed: Mapped[bool] = mapped_column(Boolean, nullable=False)
    outcome: Mapped[Optional[str]] = mapped_column(String(64))
    message: Mapped[Optional[str]] = mapped_column(String(1024))
    inputs: Mapped[Optional[dict]] = mapped_column(JSONType)
    outputs: Mapped[Optional[dict]] = mapped_column(JSONType)

    __table_args__ = (
        Index("ix_rule_executions_claim_rule", "claim_id", "rule_id"),
    )
