# SPDX-License-Identifier: MIT
"""Portfolio report: SQL views -> JSON for the dashboard and Markdown for humans."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

from sqlalchemy import Engine

from . import __version__
from .db import query

CONCENTRATION_LIMIT = Decimal("0.05")  # a single borrower above 5% of total EAD is flagged


def _num(v: object) -> float:
    return float(v) if v is not None else 0.0  # type: ignore[arg-type]


def build_report(engine: Engine) -> dict[str, Any]:
    summary = query(engine, "SELECT * FROM v_portfolio_summary")[0]
    total_ead = Decimal(str(summary["total_ead"] or 0))

    concentration = []
    for row in query(engine, "SELECT * FROM v_borrower_concentration ORDER BY ead DESC LIMIT 10"):
        share = Decimal(str(row["ead"])) / total_ead if total_ead else Decimal(0)
        concentration.append(
            {
                "borrower_id": row["borrower_id"],
                "loan_count": row["loan_count"],
                "ead": _num(row["ead"]),
                "share": round(float(share), 4),
                "breach": share > CONCENTRATION_LIMIT,
            }
        )

    def grouped(view: str, key: str) -> list[dict[str, Any]]:
        return [
            {
                key: r[key],
                "loan_count": r["loan_count"],
                "ead": _num(r["ead"]),
                "expected_loss": _num(r["expected_loss"]),
            }
            for r in query(engine, f"SELECT * FROM {view} ORDER BY {key}")  # noqa: S608
        ]

    run = query(engine, "SELECT * FROM run_log ORDER BY id DESC LIMIT 1")
    return {
        "generated_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "version": __version__,
        "summary": {
            "loan_count": summary["loan_count"],
            "total_balance": _num(summary["total_balance"]),
            "total_ead": _num(summary["total_ead"]),
            "total_expected_loss": _num(summary["total_expected_loss"]),
            "el_rate": round(_num(summary["total_expected_loss"]) / _num(total_ead), 5)
            if total_ead
            else 0.0,
            "over_limit_count": summary["over_limit_count"],
        },
        "by_rating": grouped("v_el_by_rating", "risk_rating"),
        "by_borrower_type": grouped("v_el_by_borrower_type", "borrower_type"),
        "by_province": grouped("v_el_by_province", "province"),
        "top_exposures": [
            {**r, "ead": _num(r["ead"]), "expected_loss": _num(r["expected_loss"])}
            for r in query(engine, "SELECT * FROM v_top_exposures LIMIT 10")
        ],
        "concentration": concentration,
        "rejections": [
            {"reasons": r["reasons"], "occurrences": r["occurrences"]}
            for r in query(engine, "SELECT * FROM v_rejection_reasons ORDER BY occurrences DESC")
        ],
        "last_run": {k: str(v) for k, v in run[0].items()} if run else None,
    }


def to_markdown(report: dict[str, Any]) -> str:
    s = report["summary"]
    lines = [
        "# Portfolio Risk Report",
        "",
        f"Generated {report['generated_at']} · engine v{report['version']}",
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| Loans | {s['loan_count']:,} |",
        f"| Total balance | ${s['total_balance']:,.2f} |",
        f"| Exposure at default | ${s['total_ead']:,.2f} |",
        f"| Expected loss | ${s['total_expected_loss']:,.2f} |",
        f"| EL rate | {s['el_rate']:.3%} |",
        f"| Over-limit loans | {s['over_limit_count']} |",
        "",
        "## Expected loss by rating",
        "",
        "| Rating | Loans | EAD | Expected loss |",
        "|---|---:|---:|---:|",
    ]
    lines += [
        f"| {r['risk_rating']} | {r['loan_count']} | ${r['ead']:,.2f} "
        f"| ${r['expected_loss']:,.2f} |"
        for r in report["by_rating"]
    ]
    breaches = [c for c in report["concentration"] if c["breach"]]
    lines += ["", "## Concentration", ""]
    lines += (
        [f"- **{c['borrower_id']}** holds {c['share']:.2%} of EAD (limit 5%)" for c in breaches]
        if breaches
        else ["No single borrower above the 5% limit."]
    )
    lines += ["", "## Rejected records", ""]
    lines += [f"- {r['reasons']} ({r['occurrences']})" for r in report["rejections"]] or ["None."]
    return "\n".join(lines) + "\n"


def write(report: dict[str, Any], out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "risk_report.json").write_text(json.dumps(report, indent=2, default=str))
    (out_dir / "risk_report.md").write_text(to_markdown(report))
