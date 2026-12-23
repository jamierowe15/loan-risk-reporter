"""Convert batch outputs (fixed-length records) into readable artefacts for the dashboard."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path


def lines(path: Path, lrecl: int) -> list[str]:
    data = path.read_bytes().decode().replace("\0", " ")
    return [data[i : i + lrecl].rstrip() for i in range(0, len(data), lrecl)]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    report = lines(a.work / "LNRISK.RPT", 133)
    (a.out / "LNRISK.RPT.txt").write_text("\n".join(r[1:] for r in report) + "\n")
    rejects = [
        {"record": r[:80], "reason": r[80:].strip()} for r in lines(a.work / "LNRISK.REJ", 120)
    ]
    highrisk = [r[:6] for r in lines(a.work / "HIGHRISK.DAT", 80)]
    for name in ("RECON.json", "RTGCNT.LST"):
        if (a.work / name).exists():
            shutil.copy(a.work / name, a.out / name)
    summary = {
        "report_lines": len(report),
        "rejects": rejects,
        "high_risk_watchlist": highrisk,
        "reconciliation": json.loads((a.work / "RECON.json").read_text()),
    }
    (a.out / "batch_summary.json").write_text(json.dumps(summary, indent=2))
    print(
        f"PUBLISH {len(report)} report lines, {len(rejects)} rejects, "
        f"{len(highrisk)} on watch-list -> {a.out}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
