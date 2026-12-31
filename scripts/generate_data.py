# SPDX-License-Identifier: MIT
"""Generate the synthetic loan book in every supported format.

Deterministic (seeded) so every run, test and reconciliation sees the same data.
All names and numbers are fictional.

Outputs (data/):
  loans.csv                 primary book, includes deliberately bad records
  loans.fb80.dat            same book as mainframe RECFM=FB LRECL=80 records
  vendor_feed.xml           servicing-vendor feed (XML) for the SFTP integration
"""

from __future__ import annotations

import csv
import random
import sys
from datetime import date, timedelta
from pathlib import Path
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from loan_risk.ingest import FIELDS, to_fixed

SEED = 2026
N_LOANS = 240
OUT = Path(__file__).resolve().parents[1] / "data"

TYPES = [("Retail", 0.55), ("SmallBusiness", 0.30), ("Commercial", 0.15)]
PROVS = [
    ("ON", 40),
    ("QC", 20),
    ("BC", 14),
    ("AB", 12),
    ("MB", 4),
    ("SK", 3),
    ("NS", 3),
    ("NB", 2),
    ("NL", 1),
    ("PE", 1),
]
RATINGS = [("A", 30), ("B", 32), ("C", 22), ("D", 11), ("E", 5)]
COLLATERAL = {
    "Retail": ["RealEstate", "Unsecured"],
    "SmallBusiness": ["Equipment", "Receivables", "Unsecured"],
    "Commercial": ["RealEstate", "Equipment", "Receivables"],
}
LIMITS = {
    "Retail": (5_000, 400_000),
    "SmallBusiness": (25_000, 750_000),
    "Commercial": (250_000, 6_000_000),
}


def pick(rng: random.Random, weighted: list[tuple[str, float]]) -> str:
    return rng.choices([w[0] for w in weighted], weights=[w[1] for w in weighted])[0]


def make_book() -> list[dict[str, str]]:
    rng = random.Random(SEED)
    rows = []
    borrowers = [f"B{n:05d}" for n in range(1, 181)]
    for i in range(1, N_LOANS + 1):
        btype = pick(rng, TYPES)
        lo, hi = LIMITS[btype]
        limit = round(rng.uniform(lo, hi), -2)
        balance = round(limit * rng.uniform(0.35, 1.0), 2)
        if rng.random() < 0.04:
            balance = round(limit * rng.uniform(1.01, 1.08), 2)  # over-limit control exception
        orig = date(2019, 1, 1) + timedelta(days=rng.randint(0, 2500))
        term = rng.choice([3, 5, 7, 10, 25]) if btype == "Retail" else rng.choice([3, 5, 7, 10])
        rows.append(
            {
                "loan_id": f"L{i:05d}",
                "borrower_id": rng.choice(borrowers),
                "borrower_type": btype,
                "province": pick(rng, PROVS),
                "risk_rating": pick(rng, RATINGS),
                "collateral": rng.choice(COLLATERAL[btype]),
                "balance": f"{balance:.2f}",
                "credit_limit": f"{limit:.2f}",
                "origination_date": orig.isoformat(),
                "maturity_date": orig.replace(
                    year=orig.year + term, day=min(orig.day, 28)
                ).isoformat(),
            }
        )
    # One large commercial borrower to trigger the concentration control
    rows[7].update(
        borrower_id="B00999",
        borrower_type="Commercial",
        collateral="RealEstate",
        credit_limit="9800000.00",
        balance="9450000.00",
        risk_rating="C",
    )
    rows[8].update(
        borrower_id="B00999",
        borrower_type="Commercial",
        collateral="Equipment",
        credit_limit="4200000.00",
        balance="3990000.00",
        risk_rating="D",
    )
    return rows


BAD_RECORDS = [
    {"loan_id": "L09001", "risk_rating": ""},  # missing rating
    {"loan_id": "L09002", "balance": "-5000.00"},  # negative balance
    {"loan_id": "L09003", "balance": "ABC"},  # non-numeric amount
    {"loan_id": "L09004", "province": "ZZ"},  # unknown province
    {"loan_id": "L09005", "maturity_date": "2018-01-01"},  # matures before origination
    {"loan_id": "L09006", "collateral": "Crypto"},  # unknown collateral
    {"loan_id": "L00010"},  # duplicate key
]


def with_bad_records(book: list[dict[str, str]]) -> list[dict[str, str]]:
    template = dict(book[0])
    bad = [{**template, **override} for override in BAD_RECORDS]
    return book + bad


def main() -> None:
    OUT.mkdir(exist_ok=True)
    rows = with_bad_records(make_book())
    with (OUT / "loans.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    (OUT / "loans.fb80.dat").write_text("".join(to_fixed(r) for r in rows), encoding="ascii")

    vendor = rows[:40]
    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        "<!-- SPDX-License-Identifier: MIT -->",
        '<LoanFeed vendor="Harbourview Servicing" format="v2">',
    ]
    for r in vendor:
        parts.append("  <Loan>" + "".join(f"<{k}>{escape(r[k])}</{k}>" for k in FIELDS) + "</Loan>")
    parts.append("</LoanFeed>")
    (OUT / "vendor_feed.xml").write_text("\n".join(parts) + "\n", encoding="utf-8")
    print(f"wrote {len(rows)} records ({len(BAD_RECORDS)} deliberately invalid) to {OUT}")


if __name__ == "__main__":
    main()
