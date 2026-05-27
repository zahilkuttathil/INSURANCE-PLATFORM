"""CLI runner for legacy imports."""
from __future__ import annotations

import argparse
import asyncio
import json

from api.database.bootstrap import ensure_database
from api.database.session import get_sessionmaker
from api.migrations.from_legacy import load_legacy
from api.models.claim import Claim


async def _commit(items: list[dict]) -> int:
    await ensure_database()
    factory = get_sessionmaker()
    async with factory() as session:
        for item in items:
            session.add(Claim(**{k: v for k, v in item.items() if hasattr(Claim, k)}))
        await session.commit()
        return len(items)


def main() -> None:
    parser = argparse.ArgumentParser(description="Import legacy insurance claim extracts")
    parser.add_argument("--source", required=True)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--commit", action="store_true")
    args = parser.parse_args()
    report = load_legacy(args.source)
    result = report.as_dict()
    if args.commit:
        result["committed"] = asyncio.run(_commit(report.valid))
    elif not args.dry_run:
        result["mode"] = "dry-run"
    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
