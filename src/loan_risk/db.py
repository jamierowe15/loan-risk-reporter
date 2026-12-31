# SPDX-License-Identifier: MIT
"""Persistence on SQLite (local/default) or PostgreSQL (CI, Docker, Kubernetes, Azure SQL-style).

Set DATABASE_URL, e.g. postgresql+psycopg://lrr:lrr@localhost:5432/lrr
"""

from __future__ import annotations

import os
import re
from datetime import UTC, datetime
from importlib import resources

from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Engine,
    Integer,
    MetaData,
    Numeric,
    String,
    Table,
    Text,
    create_engine,
    insert,
    text,
)

from .ingest import IngestResult

metadata = MetaData()

loans = Table(
    "loans",
    metadata,
    Column("loan_id", String(6), primary_key=True),
    Column("borrower_id", String(6), nullable=False, index=True),
    Column("borrower_type", String(13), nullable=False),
    Column("province", String(2), nullable=False),
    Column("risk_rating", String(1), nullable=False),
    Column("collateral", String(11), nullable=False),
    Column("balance", Numeric(14, 2), nullable=False),
    Column("credit_limit", Numeric(14, 2), nullable=False),
    Column("origination_date", Date, nullable=False),
    Column("maturity_date", Date, nullable=False),
    Column("pd", Numeric(6, 4), nullable=False),
    Column("lgd", Numeric(4, 2), nullable=False),
    Column("ead", Numeric(14, 2), nullable=False),
    Column("expected_loss", Numeric(14, 2), nullable=False),
    Column("risk_band", String(10), nullable=False),
    Column("over_limit", Boolean, nullable=False),
    Column("loaded_at", DateTime(timezone=True), nullable=False),
)

rejections = Table(
    "rejections",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("line_no", Integer, nullable=False),
    Column("loan_id", String(16)),
    Column("reasons", Text, nullable=False),
    Column("rejected_at", DateTime(timezone=True), nullable=False),
)

run_log = Table(
    "run_log",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("source", String(200), nullable=False),
    Column("records_read", Integer, nullable=False),
    Column("records_loaded", Integer, nullable=False),
    Column("records_rejected", Integer, nullable=False),
    Column("finished_at", DateTime(timezone=True), nullable=False),
)


def get_engine(url: str | None = None) -> Engine:
    url = url or os.getenv("DATABASE_URL") or "sqlite:///loans.db"
    return create_engine(url, future=True, pool_pre_ping=True)


def create_schema(engine: Engine) -> None:
    views_sql = resources.files("loan_risk").joinpath("sql/views.sql").read_text(encoding="utf-8")
    view_names = re.findall(r"CREATE VIEW (\w+)", views_sql)
    with engine.begin() as conn:  # views depend on tables, so they go first
        for name in reversed(view_names):
            conn.execute(text(f"DROP VIEW IF EXISTS {name}"))
    metadata.drop_all(engine)
    metadata.create_all(engine)
    with engine.begin() as conn:
        for statement in filter(None, (s.strip() for s in views_sql.split(";"))):
            conn.execute(text(statement))


def load(engine: Engine, result: IngestResult, source: str) -> None:
    now = datetime.now(UTC)
    with engine.begin() as conn:
        if result.loans:
            conn.execute(
                insert(loans),
                [{**l.model_dump(), "loaded_at": now} for l in result.loans],  # noqa: E741
            )
        if result.rejections:
            conn.execute(
                insert(rejections),
                [
                    {
                        "line_no": r.line,
                        "loan_id": r.loan_id,
                        "reasons": "; ".join(r.reasons),
                        "rejected_at": now,
                    }
                    for r in result.rejections
                ],
            )
        conn.execute(
            insert(run_log).values(
                source=source,
                records_read=result.total,
                records_loaded=len(result.loans),
                records_rejected=len(result.rejections),
                finished_at=now,
            )
        )


def query(engine: Engine, sql: str, **params: object) -> list[dict[str, object]]:
    with engine.connect() as conn:
        return [dict(r._mapping) for r in conn.execute(text(sql), params)]
