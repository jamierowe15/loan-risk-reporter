# SPDX-License-Identifier: MIT
"""Markdown summary of a pipeline run for the GitHub Actions job summary."""

from __future__ import annotations

import json
from pathlib import Path

OUT = Path("out")


def load(name: str) -> dict | list | None:
    p = OUT / name
    return json.loads(p.read_text()) if p.exists() else None


r = load("risk_report.json") or {}
s = r.get("summary", {})
print("## Loan Risk Reporter - run summary\n")
print("| Check | Result |\n|---|---|")
if s:
    print(
        f"| Expected loss | **${s['total_expected_loss']:,.2f}** on ${s['total_ead']:,.2f} EAD "
        f"({s['el_rate']:.2%}) |"
    )
recon = (load("mainframe/batch_summary.json") or {}).get("reconciliation")
if recon:
    print(
        f"| COBOL vs online reconciliation | {'✅ 0 breaks' if not recon['breaks'] else '❌ ' + str(recon['breaks']) + ' breaks'} |"
    )
ev = load("ai_evals.json")
if ev:
    print(
        f"| AI evaluation suite | {ev['passed']}/{ev['total']} passed (LLM used: {ev['llm_used']}) |"
    )
res = load("resilience.json")
if res:
    for d in res["drills"]:
        print(
            f"| DR drill: {d['name']} | {'✅' if d['passed'] else '❌'} RTO {d['rto_measured_s']}s, "
            f"RPO {d['rpo_measured_s']}s |"
        )
    if "chaos" in res:
        print(
            f"| Kubernetes chaos test | {'✅' if res['chaos']['passed'] else '❌'} "
            f"{res['chaos']['availability']:.3%} available |"
        )
st = load("status.json")
if st:
    print(f"| State of health | {st['overall']} · availability {st['slo']['availability']:.3%} |")
caps = load("capabilities.json")
if caps:
    print(f"| Capability matrix | {sum(c['verified'] for c in caps)}/{len(caps)} verified |")
