"""JWT issue/verify tests."""

from __future__ import annotations

import pytest

from api.security.jwt import JWTError, create_access_token, decode_token


def test_round_trip(settings) -> None:
    token = create_access_token(
        subject="agent-1",
        agent_type="copilot",
        scopes=["claims:write"],
        settings=settings,
    )
    payload = decode_token(token, settings=settings)
    assert payload["sub"] == "agent-1"
    assert payload["agent_type"] == "copilot"
    assert payload["scope"] == "claims:write"
    assert payload["iss"] == settings.jwt_issuer
    assert payload["aud"] == settings.jwt_audience


def test_invalid_signature_rejected(settings) -> None:
    token = create_access_token(subject="agent-1", settings=settings)
    # Tamper with the last few characters of the signature
    tampered = token[:-4] + ("AAAA" if not token.endswith("AAAA") else "BBBB")
    with pytest.raises(JWTError):
        decode_token(tampered, settings=settings)


def test_garbage_token_rejected(settings) -> None:
    with pytest.raises(JWTError):
        decode_token("not.a.jwt", settings=settings)
