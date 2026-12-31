# SPDX-License-Identifier: MIT
"""Network diagnostics for the service path: DNS -> TCP -> TLS -> HTTP, with timings.

First-line triage when a dependency is "down": which layer actually failed?
"""

from __future__ import annotations

import socket
import ssl
import time
from collections.abc import Callable
from dataclasses import asdict, dataclass
from urllib.parse import urlparse


@dataclass
class Hop:
    layer: str
    ok: bool
    ms: float
    detail: str


def _timed(fn: Callable[[], str]) -> tuple[bool, float, str]:
    start = time.perf_counter()
    try:
        detail = fn()
        return True, round((time.perf_counter() - start) * 1000, 2), detail
    except OSError as exc:
        return False, round((time.perf_counter() - start) * 1000, 2), f"{type(exc).__name__}: {exc}"


def check(url: str, timeout: float = 5.0) -> dict[str, object]:
    u = urlparse(url)
    host = u.hostname or ""
    port = u.port or (443 if u.scheme == "https" else 80)
    hops: list[Hop] = []

    ok, ms, detail = _timed(
        lambda: ", ".join(sorted({str(a[4][0]) for a in socket.getaddrinfo(host, port)}))
    )
    hops.append(Hop("DNS", ok, ms, detail))
    if ok:

        def tcp() -> str:
            with socket.create_connection((host, port), timeout=timeout) as s:
                return f"connected {s.getpeername()[0]}:{port}"

        ok, ms, detail = _timed(tcp)
        hops.append(Hop("TCP", ok, ms, detail))
    if ok and u.scheme == "https":

        def tls() -> str:
            ctx = ssl.create_default_context()
            with (
                socket.create_connection((host, port), timeout=timeout) as raw,
                ctx.wrap_socket(raw, server_hostname=host) as s,
            ):
                cert = s.getpeercert() or {}
                return f"{s.version()} cert expires {cert.get('notAfter', '?')}"

        ok, ms, detail = _timed(tls)
        hops.append(Hop("TLS", ok, ms, detail))
    failed = next((h.layer for h in hops if not h.ok), None)
    return {
        "url": url,
        "healthy": failed is None,
        "failed_layer": failed,
        "hops": [asdict(h) for h in hops],
    }
