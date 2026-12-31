# SPDX-License-Identifier: MIT
"""Expected-loss engine.

Expected Loss (EL) = PD x LGD x EAD

* PD  - probability of default, driven by the internal risk rating
* LGD - loss given default, driven by the collateral securing the loan
* EAD - exposure at default: drawn balance plus a credit-conversion
        factor (CCF) applied to the undrawn part of the limit
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

RATINGS: tuple[str, ...] = ("A", "B", "C", "D", "E")

PD_BY_RATING: dict[str, Decimal] = {
    "A": Decimal("0.0050"),
    "B": Decimal("0.0150"),
    "C": Decimal("0.0400"),
    "D": Decimal("0.1000"),
    "E": Decimal("0.2500"),
}

LGD_BY_COLLATERAL: dict[str, Decimal] = {
    "RealEstate": Decimal("0.25"),
    "Equipment": Decimal("0.40"),
    "Receivables": Decimal("0.45"),
    "Unsecured": Decimal("0.65"),
}

CCF = Decimal("0.75")  # share of the undrawn limit expected to be drawn before default
CENT = Decimal("0.01")


@dataclass(frozen=True, slots=True)
class RiskResult:
    pd: Decimal
    lgd: Decimal
    ead: Decimal
    expected_loss: Decimal


def exposure_at_default(balance: Decimal, credit_limit: Decimal) -> Decimal:
    undrawn = max(credit_limit - balance, Decimal(0))
    return (balance + CCF * undrawn).quantize(CENT, ROUND_HALF_UP)


def expected_loss(
    rating: str, collateral: str, balance: Decimal, credit_limit: Decimal
) -> RiskResult:
    """Return PD, LGD, EAD and EL for one loan."""
    try:
        pd = PD_BY_RATING[rating]
        lgd = LGD_BY_COLLATERAL[collateral]
    except KeyError as exc:  # validation should stop this earlier
        raise ValueError(f"unknown rating or collateral: {exc}") from exc
    ead = exposure_at_default(balance, credit_limit)
    el = (pd * lgd * ead).quantize(CENT, ROUND_HALF_UP)
    return RiskResult(pd=pd, lgd=lgd, ead=ead, expected_loss=el)


def risk_band(el_rate: Decimal) -> str:
    """Bucket a loan by EL as a share of EAD, for dashboards and alerting."""
    if el_rate < Decimal("0.005"):
        return "Low"
    if el_rate < Decimal("0.02"):
        return "Moderate"
    if el_rate < Decimal("0.05"):
        return "Elevated"
    return "High"
