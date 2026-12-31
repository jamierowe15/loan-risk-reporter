# SPDX-License-Identifier: MIT
"""Reconcile the COBOL batch totals with the online (Python) engine.

Fails the job (RC=12) if counts or amounts differ by even one cent - the kind of
control evidence auditors ask for when two systems compute the same figure.
"""

from __future__ import annotations

import argparse
import json
import sys
from decimal import Decimal
from pathlib import Path


def read_sum(path: Path) -> dict[str, dict[str, Decimal | int]]:
    data = path.read_bytes()
    out = {}
    for i in range(0, len(data), 80):
        rec = data[i : i + 80].decode()
        out[rec[0]] = {
            "count": int(rec[1:8]),
            "ead": Decimal(rec[8:23]) / 100,
            "el": Decimal(rec[23:38]) / 100,
        }
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sum", type=Path, required=True)
    ap.add_argument("--rej", type=Path, required=True)
    ap.add_argument("--report", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()

    cobol = read_sum(a.sum)
    report = json.loads(a.report.read_text())
    online = {r["risk_rating"]: r for r in report["by_rating"]}
    cobol_rejects = len(a.rej.read_bytes()) // 120
    online_rejects = sum(r["occurrences"] for r in report["rejections"])

    rows, breaks = [], 0
    for rating in "ABCDE":
        c, o = cobol.get(rating), online.get(rating)
        ok = bool(
            c
            and o
            and c["count"] == o["loan_count"]
            and c["ead"] == Decimal(str(o["ead"])).quantize(Decimal("0.01"))
            and c["el"] == Decimal(str(o["expected_loss"])).quantize(Decimal("0.01"))
        )
        breaks += not ok
        rows.append(
            {
                "rating": rating,
                "cobol": {k: str(v) for k, v in (c or {}).items()},
                "online": {k: o[k] for k in ("loan_count", "ead", "expected_loss")} if o else {},
                "match": ok,
            }
        )
    t = cobol["T"]
    s = report["summary"]
    total_ok = (
        t["count"] == s["loan_count"]
        and t["el"] == Decimal(str(s["total_expected_loss"])).quantize(Decimal("0.01"))
        and cobol_rejects == online_rejects
    )
    breaks += not total_ok
    result = {
        "by_rating": rows,
        "total_match": total_ok,
        "cobol_total_el": str(t["el"]),
        "online_total_el": s["total_expected_loss"],
        "cobol_rejects": cobol_rejects,
        "online_rejects": online_rejects,
        "breaks": breaks,
    }
    a.out.write_text(json.dumps(result, indent=2))
    print(
        f"RECON   COBOL EL ${t['el']:,} vs ONLINE EL ${s['total_expected_loss']:,.2f}  "
        f"REJECTS {cobol_rejects}/{online_rejects}  BREAKS={breaks}"
    )
    return 0 if breaks == 0 else 12


if __name__ == "__main__":
    sys.exit(main())
