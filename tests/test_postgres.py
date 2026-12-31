# SPDX-License-Identifier: MIT
"""Runs against a real PostgreSQL server when DATABASE_URL points at one (CI service container)."""

import os

import pytest

from loan_risk import db, report
from loan_risk.ingest import ingest, read_any

URL = os.getenv("PG_TEST_URL", "")
pytestmark = [
    pytest.mark.postgres,
    pytest.mark.skipif(not URL.startswith("postgresql"), reason="PG_TEST_URL not set"),
]


def test_full_pipeline_on_postgres(data_dir):
    engine = db.get_engine(URL)
    db.create_schema(engine)
    db.load(engine, ingest(read_any(data_dir / "loans.csv")), "loans.csv")
    rep = report.build_report(engine)
    assert rep["summary"]["loan_count"] == 240
    assert any(c["breach"] for c in rep["concentration"])
