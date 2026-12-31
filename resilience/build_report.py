# SPDX-License-Identifier: MIT
"""Combine drill results, the Kubernetes chaos test and the BIA into one resilience report."""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path

import yaml


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--drills", type=Path, required=True)
    ap.add_argument("--chaos", type=Path)
    ap.add_argument("--bia", type=Path, default=Path(__file__).with_name("bia.yaml"))
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    report = {
        "generated_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "drills": json.loads(a.drills.read_text())["drills"],
        "bia": yaml.safe_load(a.bia.read_text())["services"],
    }
    if a.chaos and a.chaos.exists():
        report["chaos"] = json.loads(a.chaos.read_text())
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(report, indent=2))
    passed = sum(d["passed"] for d in report["drills"])
    print(
        f"resilience report: {passed}/{len(report['drills'])} drills passed"
        + (
            f", chaos availability {report['chaos']['availability']:.4%}"
            if "chaos" in report
            else ""
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
