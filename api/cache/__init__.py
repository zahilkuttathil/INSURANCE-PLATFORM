"""API cache layer."""
from api.cache.backend import get_cache_backend

__all__ = ["get_cache_backend"]
