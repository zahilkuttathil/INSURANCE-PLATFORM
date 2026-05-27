"""CLI for eval suites."""
from __future__ import annotations

import argparse
import json

import mcp.resources  # noqa: F401
from mcp.evals.runner import EvalRunner


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m mcp.evals.cli")
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run")
    run.add_argument("--suite", required=True)
    args = parser.parse_args()
    if args.command == "run":
        report = EvalRunner().run(args.suite)
        print(json.dumps(report.model_dump(), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
