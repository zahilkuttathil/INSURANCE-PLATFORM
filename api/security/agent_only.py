"""@agent_only decorator and agent identity extraction.

Adapted from `docs/MCP_AND_AGENT_SECURITY_REFERENCE.md`. The reference relies on
unsigned JWT decoding; here we tighten it to use verified signatures via
`api.security.jwt.decode_token`. Supports usage as both a FastAPI decorator and
a FastAPI dependency (`require_agent`).
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from functools import wraps
from typing import Any, Awaitable, Callable, Iterable, List, Optional

from fastapi import Depends, HTTPException, Request

from api.security.agent_types import AgentType
from api.security.jwt import JWTError, decode_token

logger = logging.getLogger(__name__)


class AgentIdentity:
    """Represents an authenticated agent."""

    def __init__(
        self,
        agent_id: str,
        agent_type: AgentType,
        issuer: str,
        scopes: Optional[List[str]] = None,
        metadata: Optional[dict[str, Any]] = None,
    ) -> None:
        self.agent_id = agent_id
        self.agent_type = agent_type
        self.issuer = issuer
        self.scopes = scopes or []
        self.metadata = metadata or {}
        self.authenticated_at = datetime.now(timezone.utc)

    def has_scopes(self, required: Iterable[str]) -> bool:
        return set(required).issubset(self.scopes)


async def extract_agent_identity(request: Request) -> Optional[AgentIdentity]:
    """Best-effort extraction from headers/token. Returns None if none found.

    Precedence:
        1. Authorization: Bearer <JWT>  (Copilot / Foundry signed tokens)
        2. X-Agent-ID + X-Agent-Type    (pre-registered agents)
        3. X-MCP-Client                 (MCP protocol indicator)
    """
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        token = auth_header[7:]
        try:
            payload = decode_token(token)
        except JWTError as exc:
            logger.warning("Invalid JWT token: %s", exc)
            raise HTTPException(status_code=401, detail="Invalid agent token") from exc

        return AgentIdentity(
            agent_id=str(payload.get("sub", "")),
            agent_type=AgentType.parse(payload.get("agent_type")),
            issuer=str(payload.get("iss", "")),
            scopes=str(payload.get("scope", "")).split(),
            metadata={"token_exp": payload.get("exp"), "claims": payload},
        )

    agent_id = request.headers.get("X-Agent-ID")
    if agent_id:
        agent_type_str = request.headers.get("X-Agent-Type", "custom_orchestrator")
        return AgentIdentity(
            agent_id=agent_id,
            agent_type=AgentType.parse(agent_type_str),
            issuer="header",
        )

    mcp_client = request.headers.get("X-MCP-Client")
    if mcp_client:
        return AgentIdentity(
            agent_id=mcp_client,
            agent_type=AgentType.COPILOT,
            issuer="mcp",
        )

    return None


async def verify_agent_identity(request: Request) -> AgentIdentity:
    """Like `extract_agent_identity` but raises 401 if no agent is present."""
    agent = await extract_agent_identity(request)
    if not agent:
        raise HTTPException(
            status_code=401,
            detail="Agent authentication required (use Authorization Bearer token or X-Agent-ID header)",
        )
    client_ip = request.client.host if request.client else "unknown"
    logger.info(
        "agent_authenticated agent_id=%s type=%s ip=%s",
        agent.agent_id,
        agent.agent_type.value,
        client_ip,
    )
    return agent


def require_agent(
    *,
    agent_types: Optional[List[AgentType]] = None,
    require_scopes: Optional[List[str]] = None,
) -> Callable[[Request], Awaitable[AgentIdentity]]:
    """FastAPI dependency factory — alternative to the decorator pattern."""

    async def dependency(request: Request) -> AgentIdentity:
        agent = await verify_agent_identity(request)
        _enforce(agent, agent_types, require_scopes, request)
        request.state.agent_identity = agent
        return agent

    return dependency


def agent_only(
    agent_types: Optional[List[AgentType]] = None,
    require_scopes: Optional[List[str]] = None,
    audit_log: bool = True,
) -> Callable[[Callable[..., Awaitable[Any]]], Callable[..., Awaitable[Any]]]:
    """Decorator restricting an endpoint to authenticated AI agents.

    Usage:
        @router.post("/api/claims/{id}/payment")
        @agent_only(
            agent_types=[AgentType.COPILOT, AgentType.FOUNDRY],
            require_scopes=["payment:initiate"],
        )
        async def initiate_payment(id: str, request: Request): ...
    """

    def decorator(func: Callable[..., Awaitable[Any]]) -> Callable[..., Awaitable[Any]]:
        @wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            http_request: Optional[Request] = kwargs.get("request") or kwargs.get(
                "http_request"
            )
            if http_request is None:
                for arg in args:
                    if isinstance(arg, Request):
                        http_request = arg
                        break
            if http_request is None:
                raise RuntimeError(
                    "@agent_only requires a `request: Request` parameter on the handler"
                )

            agent = await verify_agent_identity(http_request)
            _enforce(agent, agent_types, require_scopes, http_request)

            if audit_log:
                logger.info(
                    "agent_endpoint_access agent_id=%s type=%s endpoint=%s method=%s",
                    agent.agent_id,
                    agent.agent_type.value,
                    http_request.url.path,
                    http_request.method,
                )

            http_request.state.agent_identity = agent
            return await func(*args, **kwargs)

        return wrapper

    return decorator


def _enforce(
    agent: AgentIdentity,
    agent_types: Optional[List[AgentType]],
    require_scopes: Optional[List[str]],
    request: Request,
) -> None:
    if agent_types and AgentType.ANY not in agent_types and agent.agent_type not in agent_types:
        logger.warning(
            "agent_type_forbidden agent_id=%s type=%s endpoint=%s",
            agent.agent_id,
            agent.agent_type.value,
            request.url.path,
        )
        raise HTTPException(
            status_code=403,
            detail=f"Agent type '{agent.agent_type.value}' not allowed for this operation",
        )

    if require_scopes:
        missing = set(require_scopes) - set(agent.scopes)
        if missing:
            logger.warning(
                "agent_missing_scopes agent_id=%s missing=%s", agent.agent_id, missing
            )
            raise HTTPException(
                status_code=403,
                detail=f"Missing required scopes: {', '.join(sorted(missing))}",
            )


# Re-export for convenience
__all__ = [
    "AgentIdentity",
    "agent_only",
    "extract_agent_identity",
    "require_agent",
    "verify_agent_identity",
]

# Mark Depends as used to keep import discoverable for editors
_ = Depends
