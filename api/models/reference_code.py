"""Reference codes (ICD-10, CPT, CDT, NDC, HCPCS, revenue codes, ...)."""

from __future__ import annotations

from typing import Optional

from sqlalchemy import Boolean, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from api.database.base import Base
from api.models._mixins import JSONType, TimestampMixin, UUIDPrimaryKeyMixin


class ReferenceCode(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "reference_codes"

    code_system: Mapped[str] = mapped_column(String(32), nullable=False)
    code: Mapped[str] = mapped_column(String(64), nullable=False)
    short_description: Mapped[Optional[str]] = mapped_column(String(255))
    long_description: Mapped[Optional[str]] = mapped_column(Text)
    category: Mapped[Optional[str]] = mapped_column(String(120))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    metadata_: Mapped[Optional[dict]] = mapped_column("metadata", JSONType)

    __table_args__ = (
        Index("ix_reference_codes_system_code", "code_system", "code", unique=True),
    )
