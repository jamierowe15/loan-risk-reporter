# SPDX-License-Identifier: MIT
import pytest
from fastapi.testclient import TestClient

from loan_risk.api import app


@pytest.fixture(scope="module")
def client(tmp_path_factory, data_dir):
    import os

    os.environ["DATABASE_URL"] = f"sqlite:///{tmp_path_factory.mktemp('api') / 'api.db'}"
    with TestClient(app) as c:
        yield c
    os.environ.pop("DATABASE_URL")


def auth(client, user):
    tok = client.post("/auth/token", json={"username": user}).json()["access_token"]
    return {"Authorization": f"Bearer {tok}"}


def test_health_and_ready(client):
    assert client.get("/health").json()["status"] == "ok"
    assert client.get("/ready").json()["loans"] == 240


def test_requires_token(client):
    assert client.get("/api/v1/portfolio/summary").status_code == 401


def test_viewer_can_read_summary(client):
    r = client.get("/api/v1/portfolio/summary", headers=auth(client, "ava.viewer"))
    assert r.status_code == 200 and r.json()["loan_count"] == 240
    assert "x-request-id" in r.headers


def test_xml_output(client):
    r = client.get("/api/v1/portfolio/summary?format=xml", headers=auth(client, "ava.viewer"))
    assert r.headers["content-type"].startswith("application/xml")
    assert b"<loan_count>240</loan_count>" in r.content


def test_role_based_access(client):
    assert client.get("/api/v1/loans", headers=auth(client, "ava.viewer")).status_code == 403
    r = client.get("/api/v1/loans?rating=E&limit=3", headers=auth(client, "sam.analyst"))
    assert r.status_code == 200 and all(x["risk_rating"] == "E" for x in r.json())


def test_loan_lookup_and_404(client):
    h = auth(client, "sam.analyst")
    assert client.get("/api/v1/loans/L00001", headers=h).json()["loan_id"] == "L00001"
    assert client.get("/api/v1/loans/L99999", headers=h).status_code == 404


def test_exceptions(client):
    data = client.get("/api/v1/exceptions", headers=auth(client, "sam.analyst")).json()
    assert data["concentration_breaches"] and data["over_limit"]


def test_breakdowns(client):
    h = auth(client, "ava.viewer")
    for dim in ("rating", "borrower_type", "province"):
        assert client.get(f"/api/v1/portfolio/by/{dim}", headers=h).status_code == 200
    assert client.get("/api/v1/portfolio/by/colour", headers=h).status_code == 404


def test_ai_endpoints(client):
    assert client.get("/api/v1/ai/narrative", headers=auth(client, "ava.viewer")).json()["text"]
    r = client.post(
        "/api/v1/ai/ask", json={"question": "riskiest loans?"}, headers=auth(client, "sam.analyst")
    )
    assert r.json()["trace"][0]["tool"] == "get_top_exposures"


def test_admin_batch_rerun(client):
    assert client.post("/api/v1/batch/run", headers=auth(client, "sam.analyst")).status_code == 403
    assert (
        client.post("/api/v1/batch/run", headers=auth(client, "ops.admin")).json()["loaded"] == 240
    )


def test_scim_provision_and_deprovision(client):
    admin = auth(client, "ops.admin")
    new = client.post(
        "/scim/v2/Users",
        headers=admin,
        json={"userName": "new.analyst", "roles": [{"value": "analyst"}]},
    ).json()
    user_headers = auth(client, "new.analyst")
    assert client.get("/api/v1/exceptions", headers=user_headers).status_code == 200
    client.patch(
        f"/scim/v2/Users/{new['id']}",
        headers=admin,
        json={"Operations": [{"op": "replace", "value": {"active": False}}]},
    )
    assert client.get("/api/v1/exceptions", headers=user_headers).status_code == 401
    assert client.get("/scim/v2/Users", headers=admin).json()["totalResults"] >= 4


def test_bad_token_rejected(client):
    r = client.get("/api/v1/portfolio/summary", headers={"Authorization": "Bearer nope"})
    assert r.status_code == 401


def test_metrics(client):
    body = client.get("/metrics").text
    assert "lrr_http_requests_total" in body and "lrr_portfolio_expected_loss_dollars" in body


def test_openapi_documents_every_area(client):
    tags = {
        t
        for p in client.get("/openapi.json").json()["paths"].values()
        for op in p.values()
        for t in op.get("tags", [])
    }
    assert {"operations", "portfolio", "controls", "ai", "identity"} <= tags
