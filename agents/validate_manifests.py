"""Schema validation for Copilot, Foundry, and M365 agent manifests.

Uses local structural schemas by default and can be extended to published schema
URLs when network access is available.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict, List

from jsonschema import Draft7Validator

BASE_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "minProperties": 1,
    "additionalProperties": True,
}
SCHEMAS = {
    "copilot": {**BASE_SCHEMA, "required": ["name", "description"]},
    "foundry": {**BASE_SCHEMA},
    "m365": {**BASE_SCHEMA},
}


def manifest_kind(path: Path) -> str:
    name = path.name.lower()
    if "copilot" in name:
        return "copilot"
    if "foundry" in name:
        return "foundry"
    if "m365" in name or "teams" in name:
        return "m365"
    return "generic"


def validate_manifest(path: Path) -> List[str]:
    data = json.loads(path.read_text(encoding="utf-8"))
    schema = SCHEMAS.get(manifest_kind(path), BASE_SCHEMA)
    return [e.message for e in Draft7Validator(schema).iter_errors(data)]


def validate_all(directory: Path) -> Dict[str, List[str]]:
    return {str(path): validate_manifest(path) for path in sorted(directory.glob("*manifest*.json"))}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("paths", nargs="*", default=[str(Path(__file__).resolve().parent)])
    args = parser.parse_args()
    failures = {}
    for raw in args.paths:
        path = Path(raw)
        targets = sorted(path.glob("*manifest*.json")) if path.is_dir() else [path]
        for target in targets:
            errors = validate_manifest(target)
            print(f"{target}: {'ok' if not errors else errors}")
            if errors:
                failures[str(target)] = errors
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
