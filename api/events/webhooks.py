"""Webhook subscription API and dispatcher."""
from __future__ import annotations

import asyncio
import hashlib
import hmac
import json
import uuid
from dataclasses import asdict, dataclass, field
from typing import Any

import httpx
from fastapi import APIRouter, HTTPException, Request, status
from pydantic import BaseModel, Field, HttpUrl

router = APIRouter(prefix="/api/webhooks", tags=["webhooks"])


@dataclass(slots=True)
class WebhookSubscription:
    id: str
    tenant_id: str
    url: str
    secret: str
    events: list[str] = field(default_factory=list)


_SUBSCRIPTIONS: dict[str, WebhookSubscription] = {}
DELIVERIES: list[dict[str, Any]] = []


class WebhookCreate(BaseModel):
    url: HttpUrl
    secret: str = Field(min_length=8)
    events: list[str] = Field(default_factory=list)
    tenant_id: str = "default"


@router.post("", status_code=status.HTTP_201_CREATED, summary="Register webhook subscription")
async def register_webhook(payload: WebhookCreate) -> dict:
    sub = WebhookSubscription(uuid.uuid4().hex, payload.tenant_id, str(payload.url), payload.secret, payload.events)
    _SUBSCRIPTIONS[sub.id] = sub
    data = asdict(sub)
    data.pop("secret")
    return data


@router.get("", summary="List webhook subscriptions")
async def list_webhooks(tenant_id: str = "default") -> dict:
    items = []
    for sub in _SUBSCRIPTIONS.values():
        if sub.tenant_id == tenant_id:
            data = asdict(sub); data.pop("secret"); items.append(data)
    return {"items": items, "total": len(items)}


@router.delete("/{subscription_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete webhook subscription")
async def delete_webhook(subscription_id: str) -> None:
    if subscription_id not in _SUBSCRIPTIONS:
        raise HTTPException(status_code=404, detail="Webhook subscription not found")
    _SUBSCRIPTIONS.pop(subscription_id, None)


async def dispatch_webhooks(event: dict[str, Any]) -> None:
    tasks = []
    for sub in list(_SUBSCRIPTIONS.values()):
        if sub.tenant_id != event.get("tenant_id", "default"):
            continue
        if sub.events and event.get("type") not in sub.events:
            continue
        tasks.append(_deliver(sub, event))
    if tasks:
        await asyncio.gather(*tasks, return_exceptions=True)


async def _deliver(sub: WebhookSubscription, event: dict[str, Any]) -> None:
    body = json.dumps(event, sort_keys=True).encode("utf-8")
    signature = hmac.new(sub.secret.encode("utf-8"), body, hashlib.sha256).hexdigest()
    headers = {"X-Insurance-Event": str(event.get("type")), "X-Insurance-Signature-256": f"sha256={signature}", "Content-Type": "application/json"}
    record = {"subscription_id": sub.id, "event_type": event.get("type"), "signature": headers["X-Insurance-Signature-256"], "status": "pending"}
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            response = await client.post(sub.url, content=body, headers=headers)
        record.update({"status": "delivered", "status_code": response.status_code})
    except Exception as exc:
        record.update({"status": "failed", "error": str(exc)})
    DELIVERIES.append(record)


def verify_signature(secret: str, body: bytes, signature_header: str) -> bool:
    expected = hmac.new(secret.encode("utf-8"), body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(signature_header.removeprefix("sha256="), expected)
