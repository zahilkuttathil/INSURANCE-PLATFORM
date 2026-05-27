"""Claim document — blob reference and extracted content."""

from __future__ import annotations

import uuid
from typing import Optional

from sqlalchemy import ForeignKey, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from api.database.base import Base
from api.models._mixins import GUID, JSONType, TimestampMixin, UUIDPrimaryKeyMixin


class ClaimDocument(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "claim_documents"

    claim_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("claims.id", ondelete="CASCADE"), nullable=False, index=True
    )
    document_type: Mapped[Optional[str]] = mapped_column(String(64))
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    mime_type: Mapped[Optional[str]] = mapped_column(String(120))
    content_type: Mapped[Optional[str]] = mapped_column(String(120))
    size_bytes: Mapped[Optional[int]] = mapped_column(Integer)
    sha256: Mapped[Optional[str]] = mapped_column(String(64))
    blob_url: Mapped[Optional[str]] = mapped_column(String(1024))
    blob_path: Mapped[Optional[str]] = mapped_column(String(1024))
    blob_container: Mapped[Optional[str]] = mapped_column(String(255))
    cosmos_document_id: Mapped[Optional[str]] = mapped_column(String(255))

    extraction_status: Mapped[str] = mapped_column(String(32), default="pending", nullable=False)
    extracted_content: Mapped[Optional[dict]] = mapped_column(JSONType)
    extracted_fields: Mapped[Optional[dict]] = mapped_column(JSONType)
    analyzer_name: Mapped[Optional[str]] = mapped_column(String(120))

    __table_args__ = (
        Index("ix_claim_documents_type", "claim_id", "document_type"),
    )
