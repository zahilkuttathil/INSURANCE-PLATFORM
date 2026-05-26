"""Documents / claims flagged for human review."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from api.database.base import Base
from api.models._mixins import GUID, JSONType, TimestampMixin, UUIDPrimaryKeyMixin


class DocumentNeedsAttention(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "document_needs_attention"

    claim_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(), ForeignKey("claims.id", ondelete="CASCADE"), index=True
    )
    document_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        GUID(), ForeignKey("claim_documents.id", ondelete="CASCADE"), index=True
    )

    reason_code: Mapped[str] = mapped_column(String(64), nullable=False)
    reason_detail: Mapped[Optional[str]] = mapped_column(Text)
    severity: Mapped[str] = mapped_column(String(32), default="medium", nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="open", nullable=False)

    assigned_to: Mapped[Optional[str]] = mapped_column(String(255))
    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    resolution_notes: Mapped[Optional[str]] = mapped_column(Text)

    context: Mapped[Optional[dict]] = mapped_column(JSONType)

    __table_args__ = (
        Index("ix_dna_status_severity", "status", "severity"),
    )
