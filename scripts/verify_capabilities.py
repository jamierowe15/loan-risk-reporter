"""Check every capability in capabilities.yaml has its evidence in the repository.

Writes the matrix to JSON (for the dashboard) and Markdown (for the docs site).
Exit code 1 if any evidence is missing, so the matrix can never drift from the code.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/jamierowe15/loan-risk-reporter/blob/main"


def main() -> int:
    spec = yaml.safe_load((ROOT / "capabilities.yaml").read_text())
    rows = []
    for area, caps in spec["areas"].items():
        for cid, c in caps.items():
            if set(c) != {"capability", "evidence"}:
                sys.exit(f"{cid}: quote the capability text, it contains a comma")
            missing = [p for p in c["evidence"] if not (ROOT / p).exists()]
            rows.append(
                {
                    "id": cid,
                    "area": area,
                    "capability": c["capability"],
                    "evidence": c["evidence"],
                    "verified": not missing,
                    "missing": missing,
                }
            )
    out = ROOT / "out"
    out.mkdir(exist_ok=True)
    (out / "capabilities.json").write_text(json.dumps(rows, indent=2))

    md = [
        "# Capability matrix",
        "",
        f"**{sum(r['verified'] for r in rows)} of {len(rows)}** capabilities verified by CI. "
        "Each row links to the files that prove it.",
        "",
    ]
    for area in spec["areas"]:
        md += [f"## {area}", "", "| ID | Capability | Evidence | Status |", "|---|---|---|:-:|"]
        for r in (r for r in rows if r["area"] == area):
            links = "<br>".join(f"[`{p}`]({REPO}/{p})" for p in r["evidence"])
            md.append(
                f"| {r['id']} | {r['capability']} | {links} | {'✅' if r['verified'] else '❌'} |"
            )
        md.append("")
    (ROOT / "docs" / "capabilities.md").write_text("\n".join(md))

    bad = [r for r in rows if not r["verified"]]
    print(f"capabilities: {len(rows) - len(bad)}/{len(rows)} verified")
    for r in bad:
        print(f"  MISSING {r['id']}: {', '.join(r['missing'])}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
