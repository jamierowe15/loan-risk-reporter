# SPDX-License-Identifier: MIT
"""Log analysis over the API's structured JSON logs - the same questions a Splunk search answers.

Equivalent SPL:  index=lrr msg=request | stats count, perc95(latency_ms) by path, status
"""

from __future__ import annotations

import json
import statistics
from collections import Counter, defaultdict
from collections.abc import Iterable
from typing import Any


def parse(lines: Iterable[str]) -> list[dict[str, Any]]:
    events = []
    for line in lines:
        line = line.strip()
        if line.startswith("{"):
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return events


def p95(values: list[float]) -> float:
    if not values:
        return 0.0
    if len(values) == 1:
        return values[0]
    return round(statistics.quantiles(values, n=100, method="inclusive")[94], 2)


def analyse(events: list[dict[str, Any]]) -> dict[str, Any]:
    requests = [e for e in events if e.get("msg") == "request"]
    by_path: dict[str, list[float]] = defaultdict(list)
    statuses: Counter[str] = Counter()
    for e in requests:
        by_path[e["path"]].append(float(e["latency_ms"]))
        statuses[str(e["status"])] += 1
    errors = sum(n for s, n in statuses.items() if s.startswith("5"))
    return {
        "requests": len(requests),
        "error_rate": round(errors / len(requests), 4) if requests else 0.0,
        "status_counts": dict(sorted(statuses.items())),
        "p95_latency_ms": p95([float(e["latency_ms"]) for e in requests]),
        "by_path": {
            p: {"count": len(v), "p95_ms": p95(v), "max_ms": max(v)}
            for p, v in sorted(by_path.items())
        },
        "warnings": [e for e in events if e.get("level") in ("WARNING", "ERROR")][:20],
    }
