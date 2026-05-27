"""Storage factory used by FastAPI dependencies."""
from __future__ import annotations

import os
from functools import lru_cache

from api.storage.blob_client import AzureBlobClient, BlobClientProtocol
from api.storage.local_adapter import LocalBlobClient


@lru_cache(maxsize=1)
def _client() -> BlobClientProtocol:
    if os.getenv("AZURE_STORAGE_CONNECTION_STRING") or os.getenv("AZURE_STORAGE_ACCOUNT_URL"):
        return AzureBlobClient()
    return LocalBlobClient(os.getenv("LOCAL_BLOB_ROOT", "data/blob_emulator"))


def get_blob_client() -> BlobClientProtocol:
    return _client()
