"""JWT issuance and verification."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Mapping, Optional

import jwt
from jwt import InvalidTokenError, PyJWTError

from api.config import Settings, get_settings


class JWTError(Exception):
    """Raised for any token validation failure."""


def create_access_token(
    subject: str,
    *,
    agent_type: str = "custom_orchestrator",
    scopes: Optional[list[str]] = None,
    extra_claims: Optional[Mapping[str, Any]] = None,
    expires_minutes: Optional[int] = None,
    settings: Optional[Settings] = None,
) -> str:
    """Issue a signed JWT for the given subject."""
    settings = settings or get_settings()
    now = datetime.now(timezone.utc)
    expiry = now + timedelta(minutes=expires_minutes or settings.jwt_expiry_minutes)

    payload: dict[str, Any] = {
        "sub": subject,
        "iss": settings.jwt_issuer,
        "aud": settings.jwt_audience,
        "iat": int(now.timestamp()),
        "exp": int(expiry.timestamp()),
        "agent_type": agent_type,
        "scope": " ".join(scopes or []),
    }
    if extra_claims:
        payload.update(dict(extra_claims))

    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_token(
    token: str,
    *,
    settings: Optional[Settings] = None,
    verify_audience: bool = True,
) -> dict[str, Any]:
    """Verify signature & claims; return decoded payload. Raises JWTError on failure."""
    settings = settings or get_settings()
    try:
        return jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm],
            audience=settings.jwt_audience if verify_audience else None,
            issuer=settings.jwt_issuer,
            options={"verify_aud": verify_audience},
        )
    except InvalidTokenError as exc:
        raise JWTError(f"Invalid token: {exc}") from exc
    except PyJWTError as exc:  # pragma: no cover - defensive
        raise JWTError(f"Token error: {exc}") from exc
