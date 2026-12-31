# SPDX-License-Identifier: MIT
"""Readers for every format the platform accepts: CSV, mainframe FB-80 fixed-width, XML and JSON.

All readers yield raw string dictionaries so one validation path (models.validate_row)
decides what is good and what is rejected, whatever the source.
"""

from __future__ import annotations

import csv
import json
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path

from defusedxml import ElementTree

from .models import Loan, Rejection, ScoredLoan, score, validate_row

FIELDS = (
    "loan_id",
    "borrower_id",
    "borrower_type",
    "province",
    "risk_rating",
    "collateral",
    "balance",
    "credit_limit",
    "origination_date",
    "maturity_date",
)

# Mainframe record layout - kept in step with mainframe/copybooks/LOANREC.cpy (LRECL=80, RECFM=FB)
FIXED_LAYOUT: tuple[tuple[str, int, int], ...] = (
    ("loan_id", 1, 6),
    ("borrower_id", 7, 6),
    ("borrower_type", 13, 13),
    ("province", 26, 2),
    ("risk_rating", 28, 1),
    ("collateral", 29, 11),
    ("balance", 40, 12),  # PIC 9(10)V99 - implied decimal
    ("credit_limit", 52, 12),  # PIC 9(10)V99
    ("origination_date", 64, 8),  # PIC 9(8) YYYYMMDD
    ("maturity_date", 72, 8),
)
LRECL = 80


@dataclass
class IngestResult:
    loans: list[ScoredLoan] = field(default_factory=list)
    rejections: list[Rejection] = field(default_factory=list)

    @property
    def total(self) -> int:
        return len(self.loans) + len(self.rejections)


def read_csv(path: Path) -> Iterator[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            yield {k: (v or "").strip() for k, v in row.items()}


def _ymd(value: str) -> str:
    return (
        f"{value[0:4]}-{value[4:6]}-{value[6:8]}" if value.isdigit() and len(value) == 8 else value
    )


def _implied_decimal(value: str) -> str:
    return str(Decimal(value) / 100) if value.isdigit() else value


def parse_fixed(record: str) -> dict[str, str]:
    row = {
        name: record[start - 1 : start - 1 + length].strip() for name, start, length in FIXED_LAYOUT
    }
    row["balance"] = _implied_decimal(row["balance"])
    row["credit_limit"] = _implied_decimal(row["credit_limit"])
    row["origination_date"] = _ymd(row["origination_date"])
    row["maturity_date"] = _ymd(row["maturity_date"])
    return row


def read_fixed(path: Path) -> Iterator[dict[str, str]]:
    """Read RECFM=FB LRECL=80 data: fixed records with no line terminators."""
    data = path.read_bytes().decode("ascii")
    if len(data) % LRECL:
        raise ValueError(f"{path} length {len(data)} is not a multiple of LRECL={LRECL}")
    for i in range(0, len(data), LRECL):
        yield parse_fixed(data[i : i + LRECL])


def to_fixed(loan: Loan | dict[str, str]) -> str:
    """Render one loan as an 80-byte mainframe record."""
    d = loan.model_dump(mode="json") if isinstance(loan, Loan) else loan
    out = []
    for name, _start, length in FIXED_LAYOUT:
        v = str(d[name])
        if name in ("balance", "credit_limit"):
            try:
                v = str(int((Decimal(v) * 100).to_integral_value())).zfill(length)
            except ArithmeticError:
                v = v[:length]
            out.append(v[:length].rjust(length, "0") if v.isdigit() else v[:length].ljust(length))
        elif name.endswith("_date"):
            out.append(v.replace("-", "")[:length].ljust(length))
        else:
            out.append(v[:length].ljust(length))
    record = "".join(out).ljust(LRECL)
    assert len(record) == LRECL
    return record


def read_xml(path: Path) -> Iterator[dict[str, str]]:
    """Vendor servicing feed: <LoanFeed><Loan><loan_id>..</loan_id>...</Loan></LoanFeed>."""
    root = ElementTree.parse(path).getroot()
    for node in root.iter("Loan"):
        yield {f: (node.findtext(f) or "").strip() for f in FIELDS}


def read_json(path: Path) -> Iterator[dict[str, str]]:
    for item in json.loads(path.read_text(encoding="utf-8")):
        yield {f: str(item.get(f, "")) for f in FIELDS}


def read_any(path: Path) -> Iterator[dict[str, str]]:
    match path.suffix.lower():
        case ".csv":
            return read_csv(path)
        case ".xml":
            return read_xml(path)
        case ".json":
            return read_json(path)
        case ".dat" | ".fb80":
            return read_fixed(path)
    raise ValueError(f"unsupported file type: {path.suffix}")


def ingest(rows: Iterable[dict[str, str]]) -> IngestResult:
    """Validate, de-duplicate and score every record."""
    result = IngestResult()
    seen: set[str] = set()
    for line, row in enumerate(rows, start=1):
        loan, rejection = validate_row(row, line)
        if rejection:
            result.rejections.append(rejection)
            continue
        assert loan is not None
        if loan.loan_id in seen:
            result.rejections.append(
                Rejection(line=line, loan_id=loan.loan_id, reasons=["loan_id: duplicate key"])
            )
            continue
        seen.add(loan.loan_id)
        result.loans.append(score(loan))
    return result
