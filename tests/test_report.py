# SPDX-License-Identifier: MIT
from loan_risk.report import to_markdown


def test_summary_totals(report):
    s = report["summary"]
    assert s["loan_count"] == 240
    assert round(sum(r["expected_loss"] for r in report["by_rating"]), 2) == round(
        s["total_expected_loss"], 2
    )


def test_concentration_breach_detected(report):
    breaches = {c["borrower_id"] for c in report["concentration"] if c["breach"]}
    assert "B00999" in breaches


def test_rejections_reported(report):
    assert sum(r["occurrences"] for r in report["rejections"]) == 7


def test_markdown_renders(report):
    md = to_markdown(report)
    assert "# Portfolio Risk Report" in md and "B00999" in md
