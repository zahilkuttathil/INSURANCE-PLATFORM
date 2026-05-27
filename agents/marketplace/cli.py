"""Agent marketplace command line interface."""
from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from typing import Any

from .manifest_loader import DEFAULT_INSTALLED_DIR, ManifestLoader
from .registry import get_registry


def _bootstrap() -> Any:
    return ManifestLoader().load_into_registry(), get_registry()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Insurance agent marketplace")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list")
    install = sub.add_parser("install")
    install.add_argument("manifest")
    uninstall = sub.add_parser("uninstall")
    uninstall.add_argument("agent_id")
    verify = sub.add_parser("verify")
    verify.add_argument("agent_id", nargs="?")
    args = parser.parse_args(argv)

    _, registry = _bootstrap()
    if args.command == "list":
        print(json.dumps(registry.list(), indent=2))
        return 0
    if args.command == "install":
        src = Path(args.manifest)
        data = ManifestLoader(src.parent).load_manifest(src) if src.exists() else json.loads(args.manifest)
        DEFAULT_INSTALLED_DIR.mkdir(parents=True, exist_ok=True)
        target = DEFAULT_INSTALLED_DIR / f"{data['id']}.json"
        if src.exists():
            shutil.copyfile(src, target)
        else:
            target.write_text(json.dumps(data, indent=2), encoding="utf-8")
        registry.install(data)
        print(json.dumps({"installed": data["id"], "path": str(target)}, indent=2))
        return 0
    if args.command == "uninstall":
        removed = registry.uninstall(args.agent_id)
        path = DEFAULT_INSTALLED_DIR / f"{args.agent_id}.json"
        if path.exists():
            path.unlink()
            removed = True
        print(json.dumps({"uninstalled": args.agent_id, "removed": removed}, indent=2))
        return 0 if removed else 1
    if args.command == "verify":
        print(json.dumps(registry.verify(args.agent_id), indent=2))
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
