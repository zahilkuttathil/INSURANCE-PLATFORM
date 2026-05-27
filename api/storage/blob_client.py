"""Async Azure Blob Storage adapter."""
from __future__ import annotations

import os
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from typing import Protocol


@dataclass(slots=True)
class BlobMetadata:
    container: str
    blob_name: str
    size: int
    content_type: str | None = None
    etag: str | None = None
    url: str | None = None
    created_at: datetime | None = None

    def model_dump(self) -> dict:
        return asdict(self)


class BlobClientProtocol(Protocol):
    async def upload(self, container: str, blob_name: str, data: bytes, content_type: str | None = None) -> BlobMetadata: ...
    async def download(self, container: str, blob_name: str) -> bytes: ...
    async def generate_sas(self, container: str, blob_name: str, ttl_minutes: int = 15, permissions: str = "r") -> str: ...
    async def delete(self, container: str, blob_name: str) -> None: ...
    async def list(self, container: str, prefix: str = "") -> list[BlobMetadata]: ...


class AzureBlobClient:
    """Thin async wrapper around azure-storage-blob."""

    def __init__(self, connection_string: str | None = None, account_url: str | None = None) -> None:
        try:
            from azure.storage.blob.aio import BlobServiceClient
        except ImportError as exc:  # pragma: no cover - dependency optional in local tests
            raise RuntimeError("azure-storage-blob is required for Azure blob storage") from exc
        self.connection_string = connection_string or os.getenv("AZURE_STORAGE_CONNECTION_STRING")
        self.account_url = account_url or os.getenv("AZURE_STORAGE_ACCOUNT_URL")
        if self.connection_string:
            self.service = BlobServiceClient.from_connection_string(self.connection_string)
        elif self.account_url:
            try:
                from azure.identity.aio import DefaultAzureCredential  # type: ignore
            except ImportError as exc:  # pragma: no cover
                raise RuntimeError("azure-identity is required for user delegation SAS") from exc
            self.credential = DefaultAzureCredential()
            self.service = BlobServiceClient(account_url=self.account_url, credential=self.credential)
        else:
            raise ValueError("Azure storage connection string or account URL is required")

    async def upload(self, container: str, blob_name: str, data: bytes, content_type: str | None = None) -> BlobMetadata:
        from azure.storage.blob import ContentSettings
        container_client = self.service.get_container_client(container)
        try:
            await container_client.create_container()
        except Exception:
            pass
        blob = container_client.get_blob_client(blob_name)
        await blob.upload_blob(data, overwrite=True, content_settings=ContentSettings(content_type=content_type) if content_type else None)
        props = await blob.get_blob_properties()
        return BlobMetadata(container, blob_name, int(props.size or len(data)), content_type, str(props.etag), blob.url, props.creation_time)

    async def download(self, container: str, blob_name: str) -> bytes:
        stream = await self.service.get_blob_client(container, blob_name).download_blob()
        return await stream.readall()

    async def generate_sas(self, container: str, blob_name: str, ttl_minutes: int = 15, permissions: str = "r") -> str:
        from azure.storage.blob import BlobSasPermissions, generate_blob_sas
        expiry = datetime.now(timezone.utc) + timedelta(minutes=ttl_minutes)
        account_name = self.service.account_name
        account_key = _account_key_from_connection_string(self.connection_string or "") or os.getenv("AZURE_STORAGE_ACCOUNT_KEY")
        kwargs = {"account_name": account_name, "container_name": container, "blob_name": blob_name, "permission": BlobSasPermissions.from_string(permissions), "expiry": expiry}
        if account_key:
            token = generate_blob_sas(**kwargs, account_key=account_key)
        else:  # pragma: no cover - requires Azure managed identity
            delegation_key = await self.service.get_user_delegation_key(datetime.now(timezone.utc), expiry)
            token = generate_blob_sas(**kwargs, user_delegation_key=delegation_key)
        blob_url = self.service.get_blob_client(container, blob_name).url
        return f"{blob_url}?{token}"

    async def delete(self, container: str, blob_name: str) -> None:
        await self.service.get_blob_client(container, blob_name).delete_blob(delete_snapshots="include")

    async def list(self, container: str, prefix: str = "") -> list[BlobMetadata]:
        client = self.service.get_container_client(container)
        items: list[BlobMetadata] = []
        async for blob in client.list_blobs(name_starts_with=prefix):
            items.append(BlobMetadata(container, blob.name, int(blob.size or 0), getattr(blob, "content_settings", None) and blob.content_settings.content_type, str(getattr(blob, "etag", "")), self.service.get_blob_client(container, blob.name).url, getattr(blob, "creation_time", None)))
        return items


def _account_key_from_connection_string(value: str) -> str | None:
    for part in value.split(";"):
        if part.startswith("AccountKey="):
            return part.split("=", 1)[1]
    return None
