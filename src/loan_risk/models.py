# SPDX-License-Identifier: MIT
"""Typed loan records with validation rules that mirror the batch (COBOL) edit checks."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, ValidationError, field_validator, model_validator

from .risk import LGD_BY_COLLATERAL, RATINGS, expected_loss, risk_band

BorrowerType = Literal["Retail", "Commercial", "SmallBusiness"]
PROVINCES = {"ON", "QC", "BC", "AB", "MB", "SK", "NS", "NB", "NL", "PE"}


class Loan(BaseModel):
    loan_id: str = Field(pattern=r"^L\d{5}$")
    borrower_id: str = Field(pattern=r"^B\d{5}$")
    borrower_type: BorrowerType
    province: str
    risk_rating: str
    collateral: str
    balance: Decimal = Field(ge=0, max_digits=13, decimal_places=2)
    credit_limit: Decimal = Field(gt=0, max_digits=13, decimal_places=2)
    origination_date: date
    maturity_date: date

    @field_validator("province")
    @classmethod
    def _province(cls, v: str) -> str:
        if v not in PROVINCES:
            raise ValueError(f"unknown province '{v}'")
        return v

    @field_validator("risk_rating")
    @classmethod
    def _rating(cls, v: str) -> str:
        if v not in RATINGS:
            raise ValueError(f"risk rating must be one of {', '.join(RATINGS)}")
        return v

    @field_validator("collateral")
    @classmethod
    def _collateral(cls, v: str) -> str:
        if v not in LGD_BY_COLLATERAL:
            raise ValueError(f"unknown collateral '{v}'")
        return v

    @model_validator(mode="after")
    def _dates(self) -> Loan:
        if self.maturity_date <= self.origination_date:
            raise ValueError("maturity date must be after origination date")
        return self


class ScoredLoan(Loan):
    pd: Decimal
    lgd: Decimal
    ead: Decimal
    expected_loss: Decimal
    risk_band: str
    over_limit: bool


class Rejection(BaseModel):
    line: int
    loan_id: str | None
    reasons: list[str]


def score(loan: Loan) -> ScoredLoan:
    r = expected_loss(loan.risk_rating, loan.collateral, loan.balance, loan.credit_limit)
    rate = r.expected_loss / r.ead if r.ead else Decimal(0)
    return ScoredLoan(
        **loan.model_dump(),
        pd=r.pd,
        lgd=r.lgd,
        ead=r.ead,
        expected_loss=r.expected_loss,
        risk_band=risk_band(rate),
        over_limit=loan.balance > loan.credit_limit,
    )


def validate_row(row: dict[str, str], line: int) -> tuple[Loan | None, Rejection | None]:
    """Validate one raw record. Returns (loan, None) or (None, rejection-with-reasons)."""
    try:
        return Loan.model_validate(row), None
    except ValidationError as exc:
        reasons = []
        for err in exc.errors():
            field = ".".join(str(p) for p in err["loc"]) or "record"
            reasons.append(f"{field}: {err['msg'].removeprefix('Value error, ')}")
        return None, Rejection(line=line, loan_id=row.get("loan_id") or None, reasons=reasons)
