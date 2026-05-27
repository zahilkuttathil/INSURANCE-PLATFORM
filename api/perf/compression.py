"""Response compression middleware."""
from __future__ import annotations
from fastapi.middleware.gzip import GZipMiddleware

CompressionMiddleware = GZipMiddleware
DEFAULT_MINIMUM_SIZE = 1024
