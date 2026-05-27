"""Domain event publisher with Azure Service Bus and local fallback."""
from __future__ import annotations

import asyncio
import json
import os
from datetime import datetime, timezone
from typing import Any

EventName = str
PUBLISHED_EVENTS: list[dict[str, Any]] = []


async def publish_event(event_type: EventName, payload: dict[str, Any], tenant_id: str = "default") -> dict[str, Any]:
    event = {"type": event_type, "tenant_id": tenant_id, "payload": payload, "published_at": datetime.now(timezone.utc).isoformat()}
    PUBLISHED_EVENTS.append(event)
    if os.getenv("AZURE_SERVICEBUS_CONNECTION_STRING") and os.getenv("AZURE_SERVICEBUS_TOPIC"):
        await _publish_service_bus(event)
    from api.events.webhooks import dispatch_webhooks
    await dispatch_webhooks(event)
    return event


async def _publish_service_bus(event: dict[str, Any]) -> None:  # pragma: no cover - requires Azure
    try:
        from azure.servicebus.aio import ServiceBusClient  # type: ignore
        from azure.servicebus import ServiceBusMessage  # type: ignore
    except ImportError:
        return
    client = ServiceBusClient.from_connection_string(os.environ["AZURE_SERVICEBUS_CONNECTION_STRING"])
    async with client:
        sender = client.get_topic_sender(os.environ["AZURE_SERVICEBUS_TOPIC"])
        async with sender:
            await sender.send_messages(ServiceBusMessage(json.dumps(event)))


def publish_event_background(event_type: EventName, payload: dict[str, Any], tenant_id: str = "default") -> None:
    try:
        loop = asyncio.get_running_loop()
        loop.create_task(publish_event(event_type, payload, tenant_id))
    except RuntimeError:
        asyncio.run(publish_event(event_type, payload, tenant_id))
