# SPDX-License-Identifier: MIT
from loan_risk.ingest import ingest, parse_fixed, read_any, to_fixed
from loan_risk.models import validate_row

GOOD = {
    "loan_id": "L00001",
    "borrower_id": "B00001",
    "borrower_type": "Retail",
    "province": "ON",
    "risk_rating": "B",
    "collateral": "RealEstate",
    "balance": "1000.50",
    "credit_limit": "2000.00",
    "origination_date": "2024-01-01",
    "maturity_date": "2029-01-01",
}


def test_good_row_validates():
    loan, rej = validate_row(GOOD, 1)
    assert loan is not None and rej is None


def test_bad_row_lists_every_reason():
    _, rej = validate_row({**GOOD, "risk_rating": "", "province": "ZZ"}, 7)
    assert rej.line == 7
    text = " ".join(rej.reasons)
    assert "risk_rating" in text and "province" in text


def test_maturity_before_origination_rejected():
    _, rej = validate_row({**GOOD, "maturity_date": "2020-01-01"}, 1)
    assert "maturity" in rej.reasons[0]


def test_duplicates_rejected():
    result = ingest([GOOD, GOOD])
    assert len(result.loans) == 1
    assert result.rejections[0].reasons == ["loan_id: duplicate key"]


def test_fixed_width_round_trip():
    record = to_fixed(GOOD)
    assert len(record) == 80
    back = parse_fixed(record)
    assert back["balance"] == "1000.5" and back["maturity_date"] == "2029-01-01"


def test_every_format_gives_the_same_answer(data_dir):
    csv_r = ingest(read_any(data_dir / "loans.csv"))
    fb_r = ingest(read_any(data_dir / "loans.fb80.dat"))
    assert len(csv_r.loans) == len(fb_r.loans) == 240
    assert len(csv_r.rejections) == len(fb_r.rejections) == 7
    assert sum(x.expected_loss for x in csv_r.loans) == sum(x.expected_loss for x in fb_r.loans)


def test_xml_vendor_feed(data_dir):
    result = ingest(read_any(data_dir / "vendor_feed.xml"))
    assert len(result.loans) == 40 and not result.rejections
