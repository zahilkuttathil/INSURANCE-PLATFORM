"""API versioning utilities for launch readiness."""
from api.versioning.deprecation import deprecated
from api.versioning.router import install_versioning

__all__ = ["deprecated", "install_versioning"]
