"""Filesystem-backed blob adapter for tests and local development."""
from __future__ import annotations

import asyncio
import shutil
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote

from api.storage.blob_client import BlobMetadata


class LocalBlobClient:
    def __init__(self, root: str | Path = "data/blob_emulator") -> None:
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def _path(self, container: str, blob_name: str) -> Path:
        safe = Path(container) / Path(*[p for p in blob_name.replace("\\", "/").split("/") if p and p not in {".", ".."}])
        path = (self.root / safe).resolve()
        if not str(path).startswith(str(self.root.resolve())):
            raise ValueError("Invalid blob path")
        return path

    async def upload(self, container: str, blob_name: str, data: bytes, content_type: str | None = None) -> BlobMetadata:
        path = self._path(container, blob_name)
        await asyncio.to_thread(path.parent.mkdir, parents=True, exist_ok=True)
        await asyncio.to_thread(path.write_bytes, data)
        meta = path.with_suffix(path.suffix + ".meta")
        if content_type:
            await asyncio.to_thread(meta.write_text, content_type, encoding="utf-8")
        return BlobMetadata(container, blob_name, len(data), content_type, url=f"file://{path}", created_at=datetime.now(timezone.utc))

    async def download(self, container: str, blob_name: str) -> bytes:
        return await asyncio.to_thread(self._path(container, blob_name).read_bytes)

    async def generate_sas(self, container: str, blob_name: str, ttl_minutes: int = 15, permissions: str = "r") -> str:
        expiry = int((datetime.now(timezone.utc) + timedelta(minutes=ttl_minutes)).timestamp())
        encoded = quote(blob_name)
        return f"local://{container}/{encoded}?sp={permissions}&se={expiry}&sig=local-dev"

    async def delete(self, container: str, blob_name: str) -> None:
        path = self._path(container, blob_name)
        if path.exists():
            await asyncio.to_thread(path.unlink)
        meta = path.with_suffix(path.suffix + ".meta")
        if meta.exists():
            await asyncio.to_thread(meta.unlink)

    async def list(self, container: str, prefix: str = "") -> list[BlobMetadata]:
        base = self._path(container, prefix or "") if prefix else self.root / container
        root = self.root / container
        if not root.exists():
            return []
        paths = await asyncio.to_thread(lambda: [p for p in root.rglob("*") if p.is_file() and not p.name.endswith(".meta")])
        items: list[BlobMetadata] = []
        for path in paths:
            blob_name = path.relative_to(root).as_posix()
            if prefix and not blob_name.startswith(prefix):
                continue
            meta = path.with_suffix(path.suffix + ".meta")
            content_type = meta.read_text(encoding="utf-8") if meta.exists() else None
            items.append(BlobMetadata(container, blob_name, path.stat().st_size, content_type, url=f"file://{path}", created_at=datetime.fromtimestamp(path.stat().st_ctime, timezone.utc)))
        return items

    async def clear(self) -> None:
        if self.root.exists():
            await asyncio.to_thread(shutil.rmtree, self.root)
        await asyncio.to_thread(self.root.mkdir, parents=True, exist_ok=True)
