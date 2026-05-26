"""Mixins and shared column types for ORM models.

We use a portable UUID column (CHAR(36) on SQLite, native UUID on Postgres) so
the same schema runs against SQLite (tests) and Postgres (prod).
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import CHAR, DateTime, TypeDecorator
from sqlalchemy.dialects.postgresql import JSONB, UUID as PG_UUID
from sqlalchemy.orm import Mapped, declared_attr, mapped_column
from sqlalchemy.types import JSON


class GUID(TypeDecorator):  # type: ignore[type-arg]
    """Platform-independent UUID type. Stores native UUID on PG, CHAR(36) elsewhere."""

    impl = CHAR
    cache_ok = True

    def load_dialect_impl(self, dialect: Any) -> Any:
        if dialect.name == "postgresql":
            return dialect.type_descriptor(PG_UUID(as_uuid=True))
        return dialect.type_descriptor(CHAR(36))

    def process_bind_param(self, value: Any, dialect: Any) -> Any:
        if value is None:
            return None
        if isinstance(value, uuid.UUID):
            return value if dialect.name == "postgresql" else str(value)
        return value if dialect.name == "postgresql" else str(uuid.UUID(str(value)))

    def process_result_value(self, value: Any, dialect: Any) -> Any:
        if value is None:
            return None
        if isinstance(value, uuid.UUID):
            return value
        return uuid.UUID(str(value))


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


# Cross-dialect JSON type — JSONB on PG, JSON elsewhere
JSONType = JSON().with_variant(JSONB(), "postgresql")


class UUIDPrimaryKeyMixin:
    """Provides a UUID primary key column `id`."""

    id: Mapped[uuid.UUID] = mapped_column(
        GUID(), primary_key=True, default=uuid.uuid4, nullable=False
    )


class TimestampMixin:
    """Provides `created_at` and `updated_at`."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=_utcnow,
        onupdate=_utcnow,
        nullable=False,
    )


class TableNameMixin:
    """Convert CamelCase class name into snake_case table name."""

    @declared_attr.directive
    def __tablename__(cls) -> str:  # type: ignore[override]
        name = cls.__name__
        out = [name[0].lower()]
        for ch in name[1:]:
            if ch.isupper():
                out.append("_")
                out.append(ch.lower())
            else:
                out.append(ch)
        return "".join(out)
