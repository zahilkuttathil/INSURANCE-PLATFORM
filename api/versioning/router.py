"""Version router installer.

The historical /api/* paths remain the latest-version alias. /api/v1/* is
rewritten to the same handlers today so future /api/v2 routers can be mounted
without breaking v1 consumers. OpenAPI is expanded with v1 aliases.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Callable

from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request


class VersionAliasMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):  # type: ignore[override]
        path = request.scope.get("path", "")
        if isinstance(path, str) and path.startswith("/api/v1/"):
            request.scope["path"] = "/api/" + path[len("/api/v1/"):]
        elif path == "/api/v1":
            request.scope["path"] = "/api"
        return await call_next(request)


def install_versioning(app: FastAPI) -> None:
    app.add_middleware(VersionAliasMiddleware)
    original_openapi: Callable[[], dict] | None = app.openapi

    def custom_openapi() -> dict:
        if app.openapi_schema:
            return app.openapi_schema
        schema = get_openapi(title=app.title, version=app.version, description=app.description, routes=app.routes)
        paths = schema.setdefault("paths", {})
        additions: dict[str, dict] = {}
        for path, ops in list(paths.items()):
            if path.startswith("/api/") and not path.startswith("/api/v1/"):
                v1_path = "/api/v1/" + path[len("/api/"):]
                v1_ops = deepcopy(ops)
                for method in v1_ops.values():
                    if isinstance(method, dict):
                        tags = method.setdefault("tags", [])
                        if "v1" not in tags:
                            method["tags"] = ["v1", *tags]
                additions[v1_path] = v1_ops
        paths.update(additions)
        schema["x-tagGroups"] = [
            {"name": "API v1", "tags": ["v1", "claims", "policies", "payments", "portal"]},
            {"name": "Latest API", "tags": ["claims", "policies", "payments", "admin", "health"]},
        ]
        app.openapi_schema = schema
        return schema

    app.openapi = custom_openapi  # type: ignore[method-assign]
    _ = original_openapi
