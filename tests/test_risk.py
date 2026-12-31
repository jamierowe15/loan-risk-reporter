# SPDX-License-Identifier: MIT
from decimal import Decimal

import pytest

from loan_risk.risk import expected_loss, exposure_at_default, risk_band


def test_ead_adds_ccf_share_of_undrawn_limit():
    assert exposure_at_default(Decimal("60000"), Decimal("100000")) == Decimal("90000.00")


def test_ead_never_below_balance_when_over_limit():
    assert exposure_at_default(Decimal("105000"), Decimal("100000")) == Decimal("105000.00")


def test_expected_loss_formula():
    r = expected_loss("C", "Unsecured", Decimal("100000"), Decimal("100000"))
    assert r.expected_loss == Decimal("0.04") * Decimal("0.65") * Decimal("100000")


def test_riskier_rating_means_more_loss():
    a = expected_loss("A", "RealEstate", Decimal("1000"), Decimal("1000")).expected_loss
    e = expected_loss("E", "RealEstate", Decimal("1000"), Decimal("1000")).expected_loss
    assert e > a


def test_unknown_rating_raises():
    with pytest.raises(ValueError):
        expected_loss("Z", "RealEstate", Decimal(1), Decimal(1))


@pytest.mark.parametrize(
    ("rate", "band"),
    [("0.001", "Low"), ("0.01", "Moderate"), ("0.03", "Elevated"), ("0.2", "High")],
)
def test_risk_bands(rate, band):
    assert risk_band(Decimal(rate)) == band
