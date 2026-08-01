#!/usr/bin/env python3
"""Forward newline-delimited local logs from stdin to Splunk HEC.

Lab usage:
  docker compose logs -f --no-color order-service risk-service gateway \
    | python scripts/splunk_forwarder.py

This is a learning helper. Production systems normally use an approved log agent,
OpenTelemetry Collector pipeline, or platform-native integration with buffering,
backpressure, retries, TLS verification, and secret management.
"""

from __future__ import annotations

import json
import os
import re
import socket
import ssl
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass

COMPOSE_PREFIX = re.compile(r"^(?P<service>[^|]+?)\s*\|\s?(?P<message>.*)$")


@dataclass(frozen=True)
class Settings:
    url: str
    token: str
    index: str
    sourcetype: str
    environment: str
    verify_tls: bool

    @classmethod
    def from_env(cls) -> "Settings":
        token = os.getenv("SPLUNK_HEC_TOKEN", "").strip()
        if not token:
            raise ValueError("SPLUNK_HEC_TOKEN is required")
        return cls(
            url=os.getenv(
                "SPLUNK_HEC_URL",
                "https://localhost:8088/services/collector/event",
            ),
            token=token,
            index=os.getenv("SPLUNK_INDEX", "main"),
            sourcetype=os.getenv("SPLUNK_SOURCETYPE", "orderpulse:compose"),
            environment=os.getenv("ORDERPULSE_ENV", "local"),
            verify_tls=os.getenv("SPLUNK_HEC_VERIFY_TLS", "false").lower()
            in {"1", "true", "yes"},
        )


def parse_line(line: str) -> tuple[str, str]:
    match = COMPOSE_PREFIX.match(line.rstrip("\n"))
    if not match:
        return "unknown", line.rstrip("\n")
    service = match.group("service").strip().split("-")[0]
    return service, match.group("message")


def send_event(settings: Settings, service: str, message: str) -> None:
    payload = {
        "time": time.time(),
        "host": socket.gethostname(),
        "source": f"docker-compose:{service}",
        "sourcetype": settings.sourcetype,
        "index": settings.index,
        "event": message,
        "fields": {
            "service": service,
            "environment": settings.environment,
        },
    }
    request = urllib.request.Request(
        settings.url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Splunk {settings.token}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    context = None
    if settings.url.startswith("https://") and not settings.verify_tls:
        context = ssl._create_unverified_context()  # Local self-signed lab only.
    with urllib.request.urlopen(request, timeout=10, context=context) as response:
        body = response.read().decode("utf-8")
        result = json.loads(body)
        if result.get("code") != 0:
            raise RuntimeError(f"Splunk HEC rejected event: {result}")


def main() -> int:
    try:
        settings = Settings.from_env()
    except ValueError as exc:
        print(f"configuration error: {exc}", file=sys.stderr)
        return 2

    failures = 0
    for line in sys.stdin:
        if not line.strip():
            continue
        service, message = parse_line(line)
        try:
            send_event(settings, service, message)
        except (urllib.error.URLError, TimeoutError, RuntimeError, json.JSONDecodeError) as exc:
            failures += 1
            print(f"forward failed service={service}: {exc}", file=sys.stderr)
            time.sleep(min(5, failures))
        else:
            failures = 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
