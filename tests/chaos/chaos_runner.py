#!/usr/bin/env python3
"""Lightweight chaos scenario runner for local resilience tests.

Scenarios use local HTTP mocks by default and can optionally configure a running
Toxiproxy instance through TOXIPROXY_URL (for docker-compose based fault injection).
"""
from __future__ import annotations

import argparse
import json
import os
import signal
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib import request
from urllib.error import URLError

SCENARIOS = {
    "db-connection-drop": {
        "status": 503,
        "body": {"error": "database connection dropped"},
        "toxiproxy": {"proxy": "postgres", "toxic": "timeout", "attributes": {"timeout": 0}},
    },
    "blob-503-storm": {
        "status": 503,
        "body": {"error": "blob service unavailable"},
        "toxiproxy": {"proxy": "azurite-blob", "toxic": "limit_data", "attributes": {"bytes": 0}},
    },
    "cosmos-throttle-429": {
        "status": 429,
        "headers": {"x-ms-retry-after-ms": "250"},
        "body": {"error": "request rate too large"},
        "toxiproxy": {"proxy": "cosmos", "toxic": "latency", "attributes": {"latency": 500, "jitter": 100}},
    },
    "mcp-server-crash": {
        "status": 500,
        "body": {"error": "mcp server crashed"},
        "toxiproxy": {"proxy": "mcp-server", "toxic": "reset_peer", "attributes": {"timeout": 1000}},
    },
    "network-partition": {
        "status": 504,
        "body": {"error": "network partition"},
        "toxiproxy": {"proxy": "api", "toxic": "timeout", "attributes": {"timeout": 0}},
    },
}

class ChaosHandler(BaseHTTPRequestHandler):
    scenario = SCENARIOS["network-partition"]

    def do_GET(self) -> None:  # noqa: N802
        self._send()

    def do_POST(self) -> None:  # noqa: N802
        self._send()

    def log_message(self, fmt: str, *args: object) -> None:
        sys.stderr.write("chaos-mock " + fmt % args + "\n")

    def _send(self) -> None:
        body = json.dumps(self.scenario["body"]).encode("utf-8")
        self.send_response(int(self.scenario["status"]))
        self.send_header("Content-Type", "application/json")
        for key, value in self.scenario.get("headers", {}).items():
            self.send_header(key, value)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def configure_toxiproxy(name: str, scenario: dict) -> None:
    base_url = os.getenv("TOXIPROXY_URL")
    if not base_url:
        return
    proxy = scenario["toxiproxy"]["proxy"]
    toxic_type = scenario["toxiproxy"]["toxic"]
    payload = {
        "name": f"{name}-{int(time.time())}",
        "type": toxic_type,
        "stream": "downstream",
        "toxicity": 1.0,
        "attributes": scenario["toxiproxy"].get("attributes", {}),
    }
    url = f"{base_url.rstrip('/')}/proxies/{proxy}/toxics"
    data = json.dumps(payload).encode("utf-8")
    req = request.Request(url, data=data, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with request.urlopen(req, timeout=5) as resp:  # nosec - local developer endpoint
            print(f"Configured Toxiproxy {proxy}: HTTP {resp.status}")
    except URLError as exc:
        print(f"Warning: could not configure Toxiproxy at {url}: {exc}", file=sys.stderr)


def run_mock_server(name: str, port: int, duration: int) -> None:
    ChaosHandler.scenario = SCENARIOS[name]
    server = ThreadingHTTPServer(("127.0.0.1", port), ChaosHandler)
    stop = threading.Event()

    def shutdown(_signum=None, _frame=None) -> None:
        stop.set()
        server.shutdown()

    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)

    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    print(f"Scenario '{name}' serving mock failures on http://127.0.0.1:{port} for {duration}s")
    stop.wait(duration)
    shutdown()
    thread.join(timeout=5)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run local chaos scenarios.")
    parser.add_argument("scenario", choices=sorted(SCENARIOS))
    parser.add_argument("--port", type=int, default=18080, help="Local mock HTTP port.")
    parser.add_argument("--duration", type=int, default=60, help="Scenario duration in seconds.")
    parser.add_argument("--toxiproxy", action="store_true", help="Configure TOXIPROXY_URL in addition to mock HTTP.")
    args = parser.parse_args()

    scenario = SCENARIOS[args.scenario]
    if args.toxiproxy:
        configure_toxiproxy(args.scenario, scenario)
    run_mock_server(args.scenario, args.port, args.duration)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
