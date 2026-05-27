"""Blob storage adapters for claim documents."""
from api.storage.blob_client import BlobClientProtocol, BlobMetadata
from api.storage.factory import get_blob_client

__all__ = ["BlobClientProtocol", "BlobMetadata", "get_blob_client"]
