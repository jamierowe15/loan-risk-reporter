# SPDX-License-Identifier: MIT
"""State-of-health check and SLO / error-budget calculation.

Probes each component, records the results, and computes availability against the SLO.
When a probe fails the scheduled workflow opens an ITIL incident (see .github/workflows/health.yml).
"""

from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path

import httpx

from .itsm import Incident

SLO_AVAILABILITY = 0.995  # 99.5% of probes must succeed
SLO_LATENCY_MS = 500  # p95 latency objective for the API


@dataclass
class Probe:
    name: str
    ok: bool
    latency_ms: float
    detail: str


def probe_http(name: str, url: str, expect: int = 200, timeout: float = 10) -> Probe:
    start = time.perf_counter()
    try:
        r = httpx.get(url, timeout=timeout, follow_redirects=True)
        ok = r.status_code == expect
        detail = f"HTTP {r.status_code}"
    except httpx.HTTPError as exc:
        ok, detail = False, type(exc).__name__
    return Probe(name, ok, round((time.perf_counter() - start) * 1000, 1), detail)


def error_budget(history: list[bool], slo: float = SLO_AVAILABILITY) -> dict[str, float]:
    total = len(history)
    good = sum(history)
    availability = good / total if total else 1.0
    allowed_bad = (1 - slo) * total
    bad = total - good
    remaining = 1 - (bad / allowed_bad) if allowed_bad else (1.0 if bad == 0 else 0.0)
    return {
        "probes": total,
        "availability": round(availability, 5),
        "slo": slo,
        "error_budget_remaining": round(max(remaining, -1.0), 4),
    }


def run(targets: dict[str, str], history_file: Path) -> dict[str, object]:
    probes = [probe_http(n, u) for n, u in targets.items()]
    history = json.loads(history_file.read_text()) if history_file.exists() else []
    history += [p.ok for p in probes]
    history = history[-2000:]
    history_file.parent.mkdir(parents=True, exist_ok=True)
    history_file.write_text(json.dumps(history))
    status: dict[str, object] = {
        "checked_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "overall": "operational" if all(p.ok for p in probes) else "degraded",
        "probes": [asdict(p) for p in probes],
        "slo": error_budget(history),
    }
    failed = [p for p in probes if not p.ok]
    if failed:
        inc = Incident(
            short_description=f"Health check failed: {', '.join(p.name for p in failed)}",
            description="\n".join(f"- {p.name}: {p.detail} ({p.latency_ms} ms)" for p in failed),
            impact=2 if len(failed) < len(probes) else 1,
            urgency=1,
        )
        status["incident"] = inc.to_servicenow()
        status["incident_markdown"] = inc.to_markdown()
    return status
