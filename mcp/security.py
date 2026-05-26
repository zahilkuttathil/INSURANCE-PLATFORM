"""Agent authentication & authorization for MCP routes.

Adapted from docs/MCP_AND_AGENT_SECURITY_REFERENCE.md. The @agent_only
decorator enforces that callers carry a valid agent identity (JWT bearer,
X-Agent-ID, or X-MCP-Client header).

Env vars:
    MCP_JWT_PUBLIC_KEY   - PEM public key for verifying agent JWTs
    MCP_JWT_AUDIENCE     - Expected audience claim
    MCP_JWT_ISSUER       - Expected issuer claim
    MCP_JWT_ALGORITHM    - default RS256
    MCP_ALLOW_UNVERIFIED - if "1", skip signature verification (dev only)
"""

from __future__ import annotations

import logging
import os
from datetime import datetime
from enum import Enum
from functools import wraps
from typing import Any, Callable, List, Optional

import jwt
from fastapi import HTTPException, Request

logger = logging.getLogger(__name__)


class AgentType(str, Enum):
    COPILOT = "copilot"
    FOUNDRY = "foundry"
    CUSTOM_ORCHESTRATOR = "custom_orchestrator"
    M365_AGENT = "m365_agent"
    ANY = "*"


class AgentIdentity:
    def __init__(
        self,
        agent_id: str,
        agent_type: AgentType,
        issuer: str,
        scopes: Optional[List[str]] = None,
        metadata: Optional[dict] = None,
    ) -> None:
        self.agent_id = agent_id
        self.agent_type = agent_type
        self.issuer = issuer
        self.scopes = scopes or []
        self.metadata = metadata or {}
        self.authenticated_at = datetime.utcnow()


def verify_agent_jwt(token: str) -> AgentIdentity:
    """Verify a JWT and return an AgentIdentity. Raises HTTPException on failure.

    Reusable by other services (e.g. backend api package).
    """
    public_key = os.getenv("MCP_JWT_PUBLIC_KEY")
    audience = os.getenv("MCP_JWT_AUDIENCE")
    issuer = os.getenv("MCP_JWT_ISSUER")
    algorithm = os.getenv("MCP_JWT_ALGORITHM", "RS256")
    allow_unverified = os.getenv("MCP_ALLOW_UNVERIFIED") == "1"

    try:
        if public_key:
            payload = jwt.decode(
                token,
                public_key,
                algorithms=[algorithm],
                audience=audience,
                issuer=issuer,
            )
        elif allow_unverified:
            payload = jwt.decode(token, options={"verify_signature": False})
        else:
            raise HTTPException(
                status_code=503,
                detail="Agent JWT verification not configured (MCP_JWT_PUBLIC_KEY missing).",
            )
    except jwt.InvalidTokenError as exc:
        logger.warning("Invalid agent JWT: %s", exc)
        raise HTTPException(status_code=403, detail="Invalid agent token") from exc

    return AgentIdentity(
        agent_id=payload.get("sub", "unknown"),
        agent_type=AgentType(payload.get("agent_type", "custom_orchestrator")),
        issuer=payload.get("iss", "jwt"),
        scopes=(payload.get("scope") or "").split(),
        metadata={"token_exp": payload.get("exp")},
    )


async def extract_agent_identity(request: Request) -> Optional[AgentIdentity]:
    auth = request.headers.get("Authorization", "")
    if auth.startswith("Bearer "):
        return verify_agent_jwt(auth[7:])

    agent_id = request.headers.get("X-Agent-ID")
    if agent_id:
        agent_type_str = request.headers.get("X-Agent-Type", "custom_orchestrator")
        try:
            agent_type = AgentType(agent_type_str)
        except ValueError:
            agent_type = AgentType.CUSTOM_ORCHESTRATOR
        return AgentIdentity(agent_id=agent_id, agent_type=agent_type, issuer="header")

    mcp_client = request.headers.get("X-MCP-Client")
    if mcp_client:
        return AgentIdentity(
            agent_id=mcp_client, agent_type=AgentType.COPILOT, issuer="mcp"
        )

    return None


async def verify_agent_identity(request: Request) -> AgentIdentity:
    agent = await extract_agent_identity(request)
    if not agent:
        raise HTTPException(
            status_code=401,
            detail="Agent authentication required (Authorization, X-Agent-ID, or X-MCP-Client header).",
        )
    client_ip = request.client.host if request.client else "unknown"
    logger.info(
        "agent_authenticated agent_id=%s type=%s ip=%s",
        agent.agent_id,
        agent.agent_type.value,
        client_ip,
    )
    return agent


def agent_only(
    agent_types: Optional[List[AgentType]] = None,
    require_scopes: Optional[List[str]] = None,
    audit_log: bool = True,
) -> Callable:
    """Decorator restricting an endpoint to authenticated AI agents."""

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            request: Optional[Request] = kwargs.get("request") or kwargs.get(
                "http_request"
            )
            if request is None:
                for a in args:
                    if isinstance(a, Request):
                        request = a
                        break
            if request is None:
                raise RuntimeError(
                    "@agent_only requires a FastAPI Request parameter named 'request'."
                )

            agent = await verify_agent_identity(request)

            if agent_types and agent.agent_type not in agent_types:
                raise HTTPException(
                    status_code=403,
                    detail=f"Agent type '{agent.agent_type.value}' not allowed.",
                )

            if require_scopes:
                missing = set(require_scopes) - set(agent.scopes)
                if missing:
                    raise HTTPException(
                        status_code=403,
                        detail=f"Missing required scopes: {', '.join(sorted(missing))}",
                    )

            if audit_log:
                logger.info(
                    "agent_endpoint_access agent_id=%s type=%s path=%s method=%s",
                    agent.agent_id,
                    agent.agent_type.value,
                    request.url.path,
                    request.method,
                )

            request.state.agent_identity = agent
            return await func(*args, **kwargs)

        return wrapper

    return decorator
