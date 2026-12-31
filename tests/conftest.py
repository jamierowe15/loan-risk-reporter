# SPDX-License-Identifier: MIT
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("LLM_DISABLED", "1")  # tests never call a live model
os.environ.setdefault("DATA_FILE", str(ROOT / "data" / "loans.csv"))
sys.path.insert(0, str(ROOT / "scripts"))


@pytest.fixture(scope="session")
def data_dir() -> Path:
    if not (ROOT / "data" / "loans.csv").exists():
        import generate_data

        generate_data.main()
    return ROOT / "data"


@pytest.fixture(scope="session")
def report(data_dir, tmp_path_factory):
    from loan_risk import db
    from loan_risk import report as rpt
    from loan_risk.ingest import ingest, read_any

    engine = db.get_engine(f"sqlite:///{tmp_path_factory.mktemp('db') / 't.db'}")
    db.create_schema(engine)
    db.load(engine, ingest(read_any(data_dir / "loans.csv")), "loans.csv")
    return rpt.build_report(engine)
