"""RAG maintenance CLI."""
from __future__ import annotations

import argparse
import asyncio
import json

from mcp.rag.indexer import RAGIndexer


async def _reindex() -> None:
    indexer = RAGIndexer()
    stats = await indexer.index_documents()
    print(json.dumps({"status": "ok", **stats}, sort_keys=True))


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m mcp.rag.cli")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("reindex", help="Rebuild the local RAG index")
    args = parser.parse_args()
    if args.command == "reindex":
        asyncio.run(_reindex())


if __name__ == "__main__":
    main()
