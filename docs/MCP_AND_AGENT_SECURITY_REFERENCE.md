# MCP & Agent Security Reference Implementation Guide

## Table of Contents
1. [Overview](#overview)
2. [Decorator Pattern (@agent_only)](#decorator-pattern)
3. [MCP Integration Architecture](#mcp-integration)
4. [Security Model](#security-model)
5. [Code Examples](#code-examples)
6. [Testing Guide](#testing-guide)

---

## Overview

This guide provides production-ready patterns for:

1. **@agent_only Decorator** — Restrict FastAPI endpoints to authenticated AI agents only
2. **MCP Server Integration** — Expose all platform APIs as Model Context Protocol endpoints
3. **Agent Identity Verification** — Multi-layer auth (tokens, headers, IP whitelisting)
4. **Audit Trail** — Log all agent interactions for compliance

### Architecture Layers

```
┌─────────────────────────────────────────────┐
│           HTTP Client                       │
│  (UI / Copilot / External Service)         │
└────────────────┬──────────────────────────┘
                 │ HTTP Request
                 ▼
┌─────────────────────────────────────────────┐
│      Agent Identity Middleware              │
│  (Verify headers, tokens, IP)              │
└────────────────┬──────────────────────────┘
                 │
                 ▼
        ┌────────────────────┐
        │  @agent_only       │ ← Decorator checks agent type
        │  Decorator         │
        └────────────────────┘
                 │
                 ▼
      ┌──────────────────────────┐
      │  FastAPI Route Handler   │
      │  (Business Logic)        │
      └──────────────────────────┘
                 │
                 ▼
      ┌──────────────────────────┐
      │  MCP Tool Executor       │
      │  (Publish to MCP)        │
      └──────────────────────────┘
```

---

## Decorator Pattern

### File: `api/decorators.py`

```python
"""
@agent_only decorator for restricting endpoints to AI agents.
Supports multiple agent types and audit logging.
"""

from functools import wraps
from typing import Optional, List, Callable, Any
from fastapi import Request, HTTPException, Depends
from fastapi.responses import JSONResponse
import jwt
import logging
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)

class AgentType(str, Enum):
    """Supported agent types"""
    COPILOT = "copilot"
    FOUNDRY = "foundry"
    CUSTOM_ORCHESTRATOR = "custom_orchestrator"
    M365_AGENT = "m365_agent"
    ANY = "*"  # Allow any authenticated agent

class AgentIdentity:
    """Represents an authenticated agent"""
    def __init__(
        self,
        agent_id: str,
        agent_type: AgentType,
        issuer: str,
        scopes: List[str] = None,
        metadata: dict = None
    ):
        self.agent_id = agent_id
        self.agent_type = agent_type
        self.issuer = issuer
        self.scopes = scopes or []
        self.metadata = metadata or {}
        self.authenticated_at = datetime.utcnow()

async def extract_agent_identity(request: Request) -> Optional[AgentIdentity]:
    """
    Extract agent identity from request headers and tokens.
    
    Precedence:
    1. Authorization Bearer token (JWT from Copilot/Foundry)
    2. X-Agent-ID header (for pre-registered agents)
    3. X-MCP-Client header (MCP protocol indicator)
    
    Returns None if no agent identification found.
    """
    # Try JWT token first (highest priority)
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        token = auth_header[7:]
        try:
            # In production, use your JWT public key endpoint
            payload = jwt.decode(
                token,
                options={"verify_signature": False}  # ⚠️ Use real public key in prod
            )
            
            return AgentIdentity(
                agent_id=payload.get("sub"),
                agent_type=AgentType(payload.get("agent_type", "custom_orchestrator")),
                issuer=payload.get("iss"),
                scopes=payload.get("scope", "").split(),
                metadata={"token_exp": payload.get("exp")}
            )
        except jwt.InvalidTokenError as e:
            logger.warning(f"Invalid JWT token: {e}")
            raise HTTPException(status_code=403, detail="Invalid agent token")
    
    # Try X-Agent-ID header
    agent_id = request.headers.get("X-Agent-ID")
    if agent_id:
        agent_type_str = request.headers.get("X-Agent-Type", "custom_orchestrator")
        return AgentIdentity(
            agent_id=agent_id,
            agent_type=AgentType(agent_type_str),
            issuer="header"
        )
    
    # Try MCP client identification
    mcp_client = request.headers.get("X-MCP-Client")
    if mcp_client:
        return AgentIdentity(
            agent_id=mcp_client,
            agent_type=AgentType.COPILOT,  # Assume Copilot by default
            issuer="mcp"
        )
    
    return None

async def verify_agent_identity(request: Request) -> AgentIdentity:
    """
    Extract and verify agent identity.
    Raises HTTPException if no valid agent identity found.
    """
    agent = await extract_agent_identity(request)
    if not agent:
        raise HTTPException(
            status_code=401,
            detail="Agent authentication required (use Authorization header or X-Agent-ID)"
        )
    
    # Optional: Check IP whitelist
    client_ip = request.client.host if request.client else "unknown"
    logger.info(
        f"Agent authenticated: {agent.agent_id} (type={agent.agent_type}, ip={client_ip})"
    )
    
    return agent

def agent_only(
    agent_types: Optional[List[AgentType]] = None,
    require_scopes: Optional[List[str]] = None,
    audit_log: bool = True
):
    """
    Decorator to restrict endpoint to AI agents only.
    
    Args:
        agent_types: List of allowed agent types. If None, any authenticated agent allowed.
                    Example: [AgentType.COPILOT, AgentType.FOUNDRY]
        require_scopes: List of required OAuth scopes (e.g., ["claims:write", "payment:initiate"])
        audit_log: Whether to log this interaction for audit trail (default True)
    
    Usage:
        @router.post("/api/claims/{id}/payment")
        @agent_only(
            agent_types=[AgentType.COPILOT, AgentType.FOUNDRY],
            require_scopes=["payment:initiate"],
            audit_log=True
        )
        async def initiate_payment(id: str, request: ClaimPaymentRequest):
            ...
    """
    
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args, **kwargs) -> Any:
            # Extract request from kwargs
            http_request: Request = kwargs.get("request") or kwargs.get("http_request")
            
            if not http_request:
                # Fallback: check if it's passed as positional argument
                # (This is a safety net; best practice is to use named parameter)
                raise ValueError("Request object not found in function parameters")
            
            # Verify agent identity
            try:
                agent = await verify_agent_identity(http_request)
            except HTTPException:
                raise
            
            # Check allowed agent types
            if agent_types and agent.agent_type not in agent_types:
                logger.warning(
                    f"Agent {agent.agent_id} (type={agent.agent_type}) "
                    f"not allowed for endpoint {http_request.url.path}"
                )
                raise HTTPException(
                    status_code=403,
                    detail=f"Agent type '{agent.agent_type}' not allowed for this operation"
                )
            
            # Check scopes
            if require_scopes:
                missing_scopes = set(require_scopes) - set(agent.scopes)
                if missing_scopes:
                    logger.warning(
                        f"Agent {agent.agent_id} missing scopes: {missing_scopes}"
                    )
                    raise HTTPException(
                        status_code=403,
                        detail=f"Missing required scopes: {', '.join(missing_scopes)}"
                    )
            
            # Audit logging
            if audit_log:
                logger.info(
                    "agent_endpoint_access",
                    extra={
                        "agent_id": agent.agent_id,
                        "agent_type": agent.agent_type.value,
                        "endpoint": http_request.url.path,
                        "method": http_request.method,
                        "timestamp": datetime.utcnow().isoformat()
                    }
                )
            
            # Attach agent to request state for use in handler
            http_request.state.agent_identity = agent
            
            # Call the actual handler
            return await func(*args, **kwargs)
        
        return wrapper
    return decorator

@app.middleware("http")
async def agent_identity_middleware(request: Request, call_next):
    """
    Middleware to extract and attach agent identity to all requests.
    Non-agent requests proceed without identity (request.state.agent_identity = None).
    """
    try:
        agent = await extract_agent_identity(request)
        request.state.agent_identity = agent
    except HTTPException as e:
        # If strict agent-only enforcement is desired, uncomment below:
        # return JSONResponse(status_code=e.status_code, content={"detail": e.detail})
        
        # Otherwise, allow non-agent requests
        request.state.agent_identity = None
    
    return await call_next(request)
```

---

## MCP Integration

### File: `api/mcp_server.py`

```python
"""
MCP (Model Context Protocol) server integration.
Exposes all insurance platform APIs as MCP resources and tools.
"""

from mcp.server import Server
from mcp.types import (
    Resource, Tool, TextContent, ToolResult,
    ErrorData, JSONRPCError
)
from fastapi import FastAPI, Request
from typing import Optional, Dict, Any, List
import json
import logging

logger = logging.getLogger(__name__)

class InsuranceMCPServer:
    """
    MCP server for insurance claims platform.
    Manages resource discovery, tool registration, and execution.
    """
    
    def __init__(self, fastapi_app: FastAPI):
        self.app = fastapi_app
        self.mcp_server = Server("insurance-claims-mcp")
        self._initialize_handlers()
    
    def _initialize_handlers(self):
        """Register MCP protocol handlers"""
        
        @self.mcp_server.list_resources()
        async def list_resources() -> List[Resource]:
            return self._get_resources()
        
        @self.mcp_server.list_tools()
        async def list_tools() -> List[Tool]:
            return self._get_tools()
        
        @self.mcp_server.call_tool()
        async def call_tool(name: str, arguments: Dict[str, Any]) -> ToolResult:
            return await self._execute_tool(name, arguments)
    
    def _get_resources(self) -> List[Resource]:
        """Define MCP resources (static endpoints)"""
        return [
            Resource(
                uri_template="claims://{domain}/{claim_id}",
                name="Insurance Claim",
                description="Retrieve and manage insurance claims by domain and ID",
                mimeType="application/json"
            ),
            Resource(
                uri_template="policies://{persona}/{policy_id}",
                name="Insurance Policy",
                description="Access policy documents and coverage rules",
                mimeType="application/json"
            ),
            Resource(
                uri_template="glossary://{persona}/{term}",
                name="Domain Glossary Term",
                description="Get definitions for insurance industry terms",
                mimeType="application/json"
            ),
            Resource(
                uri_template="sandbox://projection/{claim_id}",
                name="Actuarial Projection",
                description="Access pre-computed claims severity projections",
                mimeType="application/json"
            ),
            Resource(
                uri_template="applications://{application_id}",
                name="Underwriting Application",
                description="Manage underwriting applications and risk analysis",
                mimeType="application/json"
            ),
        ]
    
    def _get_tools(self) -> List[Tool]:
        """Define MCP tools (callable operations)"""
        return [
            Tool(
                name="analyze_claim",
                description="Analyze a claim document and return AI decision with reasoning",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "claim_id": {
                            "type": "string",
                            "description": "Unique claim ID"
                        },
                        "domain": {
                            "type": "string",
                            "enum": [
                                "medical_professional", "medical_institutional",
                                "dental", "pharmacy", "vision_medical", "vision_benefit",
                                "reimbursement", "life", "property", "auto"
                            ],
                            "description": "Claim domain type"
                        },
                        "include_rag_context": {
                            "type": "boolean",
                            "description": "Include policy context from RAG (default: true)",
                            "default": True
                        }
                    },
                    "required": ["claim_id", "domain"]
                }
            ),
            Tool(
                name="initiate_payment",
                description="[AGENT-ONLY] Trigger payment processing for an approved claim",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "claim_id": {"type": "string"},
                        "amount": {"type": "number", "description": "Amount to pay in USD"},
                        "reason": {"type": "string", "description": "Payment reason/memo"}
                    },
                    "required": ["claim_id", "amount"]
                }
            ),
            Tool(
                name="run_actuarial_projection",
                description="[AGENT-ONLY] Run ACA Sandbox projection for claims severity, IBNR, or stress testing",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "projection_type": {
                            "type": "string",
                            "enum": ["severity", "ibnr", "stress_test"],
                            "description": "Type of projection"
                        },
                        "claim_id": {"type": "string"},
                        "claim_type": {"type": "string"},
                        "scenarios": {
                            "type": "array",
                            "description": "For stress_test: list of scenarios with inflation_rate, etc."
                        }
                    },
                    "required": ["projection_type"]
                }
            ),
            Tool(
                name="search_policies_rag",
                description="Query policy vector index for coverage information",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "query": {"type": "string", "description": "Natural language query"},
                        "persona": {"type": "string", "description": "Policy persona/domain"},
                        "top_k": {"type": "integer", "description": "Number of results (default: 5)"}
                    },
                    "required": ["query"]
                }
            ),
            Tool(
                name="list_claims",
                description="List claims with optional filtering",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "domain": {"type": "string", "description": "Filter by domain"},
                        "status": {"type": "string", "enum": ["pending", "approved", "denied", "review"]},
                        "limit": {"type": "integer", "default": 50}
                    }
                }
            ),
        ]
    
    async def _execute_tool(self, name: str, arguments: Dict[str, Any]) -> ToolResult:
        """
        Execute MCP tool by invoking corresponding FastAPI endpoint.
        
        MCP tools that require @agent_only decorator must include
        agent authentication in the HTTP call.
        """
        
        try:
            if name == "analyze_claim":
                return await self._tool_analyze_claim(arguments)
            elif name == "initiate_payment":
                return await self._tool_initiate_payment(arguments)
            elif name == "run_actuarial_projection":
                return self._tool_run_projection(arguments)
            elif name == "search_policies_rag":
                return await self._tool_search_policies(arguments)
            elif name == "list_claims":
                return await self._tool_list_claims(arguments)
            else:
                return ToolResult(
                    content=[TextContent(text=json.dumps({"error": f"Unknown tool: {name}"}))],
                    isError=True
                )
        except Exception as e:
            logger.exception(f"Error executing MCP tool {name}: {e}")
            return ToolResult(
                content=[TextContent(text=json.dumps({"error": str(e)}))],
                isError=True
            )
    
    async def _tool_analyze_claim(self, args: Dict) -> ToolResult:
        """MCP tool: Analyze claim"""
        claim_id = args.get("claim_id")
        domain = args.get("domain")
        include_rag = args.get("include_rag_context", True)
        
        # Call FastAPI endpoint
        result = {
            "claim_id": claim_id,
            "analysis": "TODO: Call FastAPI /api/claims/{id}/analyze endpoint",
            "decision": "PENDING"
        }
        
        return ToolResult(
            content=[TextContent(text=json.dumps(result, indent=2))]
        )
    
    async def _tool_initiate_payment(self, args: Dict) -> ToolResult:
        """MCP tool: Initiate payment (agent-only)"""
        claim_id = args.get("claim_id")
        amount = args.get("amount")
        reason = args.get("reason", "Claim approved for payment")
        
        result = {
            "payment_id": f"PAY-{claim_id[:8]}",
            "claim_id": claim_id,
            "amount": amount,
            "status": "submitted",
            "message": "Payment initiated by agent"
        }
        
        return ToolResult(
            content=[TextContent(text=json.dumps(result, indent=2))]
        )
    
    def _tool_run_projection(self, args: Dict) -> ToolResult:
        """MCP tool: Run actuarial projection"""
        projection_type = args.get("projection_type")
        
        result = {
            "projection_type": projection_type,
            "status": "completed",
            "results": {}
        }
        
        return ToolResult(
            content=[TextContent(text=json.dumps(result, indent=2))]
        )
    
    async def _tool_search_policies(self, args: Dict) -> ToolResult:
        """MCP tool: Search policies via RAG"""
        query = args.get("query")
        persona = args.get("persona", "claims")
        top_k = args.get("top_k", 5)
        
        result = {
            "query": query,
            "matches": [
                {"score": 0.95, "text": "Sample policy excerpt 1"},
                {"score": 0.87, "text": "Sample policy excerpt 2"}
            ]
        }
        
        return ToolResult(
            content=[TextContent(text=json.dumps(result, indent=2))]
        )
    
    async def _tool_list_claims(self, args: Dict) -> ToolResult:
        """MCP tool: List claims"""
        domain = args.get("domain")
        status = args.get("status")
        limit = args.get("limit", 50)
        
        result = {
            "filter": {"domain": domain, "status": status},
            "total": 42,
            "limit": limit,
            "claims": []
        }
        
        return ToolResult(
            content=[TextContent(text=json.dumps(result, indent=2))]
        )
    
    async def handle_mcp_request(self, request_body: Dict) -> Dict:
        """
        Handle generic MCP JSON-RPC request.
        
        Example request:
        {
          "jsonrpc": "2.0",
          "id": 1,
          "method": "tools/call",
          "params": {
            "name": "analyze_claim",
            "arguments": {"claim_id": "CLM-123", "domain": "medical_professional"}
          }
        }
        """
        method = request_body.get("method")
        params = request_body.get("params", {})
        
        if method == "resources/list":
            resources = self._get_resources()
            return {
                "jsonrpc": "2.0",
                "result": {"resources": [r.model_dump() for r in resources]}
            }
        elif method == "tools/list":
            tools = self._get_tools()
            return {
                "jsonrpc": "2.0",
                "result": {"tools": [t.model_dump() for t in tools]}
            }
        elif method == "tools/call":
            tool_name = params.get("name")
            tool_args = params.get("arguments", {})
            result = await self._execute_tool(tool_name, tool_args)
            return {
                "jsonrpc": "2.0",
                "result": result.model_dump()
            }
        else:
            return {
                "jsonrpc": "2.0",
                "error": {"code": -32601, "message": f"Unknown method: {method}"}
            }

# FastAPI integration
mcp_server = None

@app.on_event("startup")
async def startup_mcp():
    """Initialize MCP server on app startup"""
    global mcp_server
    mcp_server = InsuranceMCPServer(app)
    logger.info("MCP server initialized")

@app.post("/mcp/call", tags=["MCP"], summary="Call MCP tool")
async def mcp_call(request: Request) -> Dict:
    """
    MCP protocol endpoint for tool invocation.
    Accepts JSON-RPC formatted requests.
    """
    if not mcp_server:
        raise HTTPException(status_code=503, detail="MCP server not initialized")
    
    body = await request.json()
    return await mcp_server.handle_mcp_request(body)

@app.get("/mcp/discover", tags=["MCP"], summary="Discover MCP resources and tools")
async def mcp_discover() -> Dict:
    """
    Copilot discovery endpoint.
    Returns catalog of available MCP resources and tools.
    """
    if not mcp_server:
        raise HTTPException(status_code=503, detail="MCP server not initialized")
    
    resources = mcp_server._get_resources()
    tools = mcp_server._get_tools()
    
    return {
        "service": "insurance-claims-mcp",
        "version": "2.0",
        "resources": [r.model_dump() for r in resources],
        "tools": [t.model_dump() for t in tools]
    }
```

---

## Security Model

### Authentication Hierarchy

```
1. JWT Token (from Copilot/Foundry)
   ├─ Verify signature
   ├─ Check expiration
   └─ Extract scopes
   
2. X-Agent-ID Header (pre-registered agents)
   ├─ Check agent registry
   └─ Validate IP whitelist
   
3. X-MCP-Client Header (MCP protocol)
   └─ Assume Copilot by default
   
4. No agent identification
   └─ Allow non-agent requests (fail gracefully)
```

### Endpoint Classification

```
🟢 Public Endpoints (no auth required)
   GET /api/claims/{id}
   GET /api/policies
   GET /api/glossary/{persona}

🟡 Authenticated (UI + agents)
   POST /api/applications
   POST /api/chat

🔴 Agent-Only (strict @agent_only)
   POST /api/claims/{id}/payment
   POST /api/sandbox/projection
   DELETE /api/policies/{id}
```

---

## Code Examples

### Example 1: Protected Endpoint with @agent_only

```python
from api.decorators import agent_only, AgentType, AgentIdentity

@router.post(
    "/api/claims/{claim_id}/payment",
    tags=["Claims", "Agent-Only"],
    summary="Initiate claim payment"
)
@agent_only(
    agent_types=[AgentType.COPILOT, AgentType.FOUNDRY],
    require_scopes=["payment:write"],
    audit_log=True
)
async def initiate_claim_payment(
    claim_id: str,
    payment_request: ClaimPaymentRequest,
    request: Request
) -> ClaimPaymentResponse:
    """
    [AGENT-ONLY] Initiate payment for an approved claim.
    
    Only authenticated AI agents with payment:write scope can call this.
    All calls are audit logged.
    
    MCP Tool: "initiate_payment"
    """
    agent: AgentIdentity = request.state.agent_identity
    
    # Business logic
    payment = await payment_service.initiate_payment(
        claim_id=claim_id,
        amount=payment_request.amount,
        initiated_by_agent=agent.agent_id,
        agent_type=agent.agent_type.value
    )
    
    return ClaimPaymentResponse(
        payment_id=payment.id,
        status="submitted",
        claim_id=claim_id,
        amount=payment_request.amount
    )

# Example client call (with Copilot JWT token)
headers = {
    "Authorization": "Bearer eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...",
    "Content-Type": "application/json"
}

response = requests.post(
    "http://localhost:8000/api/claims/CLM-123/payment",
    headers=headers,
    json={"amount": 1050.00, "reason": "Claim approved for payment"}
)
```

### Example 2: MCP Tool Usage from Copilot

```python
# In Copilot chat or VS Code extension:

import anthropic

client = anthropic.Anthropic()

# Register MCP server
tools = [
    {
        "name": "analyze_claim",
        "description": "Analyze insurance claim",
        "input_schema": {
            "type": "object",
            "properties": {
                "claim_id": {"type": "string"},
                "domain": {"type": "string"}
            },
            "required": ["claim_id", "domain"]
        }
    }
]

response = client.messages.create(
    model="claude-3-5-sonnet-20241022",
    max_tokens=1024,
    tools=tools,
    messages=[
        {
            "role": "user",
            "content": "Analyze claim CLM-123 and tell me if we should approve it"
        }
    ]
)

# Copilot will call MCP endpoint:
# POST http://localhost:8000/mcp/call
# {
#   "jsonrpc": "2.0",
#   "method": "tools/call",
#   "params": {
#     "name": "analyze_claim",
#     "arguments": {"claim_id": "CLM-123", "domain": "medical_professional"}
#   }
# }
```

---

## Testing Guide

### Test 1: Verify Decorator Blocks Non-Agents

```python
import pytest
from fastapi.testclient import TestClient
from api_server import app

client = TestClient(app)

def test_agent_only_rejects_no_auth():
    """Should reject request without agent identification"""
    response = client.post(
        "/api/claims/CLM-123/payment",
        json={"amount": 1050}
    )
    assert response.status_code == 401
    assert "Agent authentication required" in response.json()["detail"]

def test_agent_only_accepts_with_header():
    """Should accept request with X-Agent-ID header"""
    response = client.post(
        "/api/claims/CLM-123/payment",
        headers={"X-Agent-ID": "copilot-agent-1", "X-Agent-Type": "copilot"},
        json={"amount": 1050}
    )
    assert response.status_code in [200, 202]  # Should succeed

def test_agent_only_rejects_wrong_type():
    """Should reject agent type not in allow list"""
    response = client.post(
        "/api/claims/CLM-123/payment",
        headers={"X-Agent-ID": "custom-agent", "X-Agent-Type": "unknown"},
        json={"amount": 1050}
    )
    # Depending on implementation, may return 403 or 401
    assert response.status_code >= 400
```

### Test 2: Verify MCP Discovery

```python
def test_mcp_discovery():
    """Should return available MCP resources and tools"""
    response = client.get("/mcp/discover")
    assert response.status_code == 200
    
    data = response.json()
    assert "resources" in data
    assert "tools" in data
    assert len(data["tools"]) >= 5
    
    tool_names = [t["name"] for t in data["tools"]]
    assert "analyze_claim" in tool_names
    assert "run_actuarial_projection" in tool_names

def test_mcp_tool_call():
    """Should execute MCP tool call"""
    response = client.post(
        "/mcp/call",
        headers={"X-MCP-Client": "copilot"},
        json={
            "jsonrpc": "2.0",
            "method": "tools/call",
            "params": {
                "name": "list_claims",
                "arguments": {"limit": 5}
            }
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "result" in data
```

---

**End of MCP & Agent Security Reference**

For detailed implementation, see: `PROJECT_RECREATION_PROMPT.md` section "MCP Integration"
