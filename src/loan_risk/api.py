# SPDX-License-Identifier: MIT
"""REST API (FastAPI). Live OpenAPI docs at /docs; JSON by default, XML on request."""

from __future__ import annotations

import logging
import os
import time
import uuid
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated, Any
from xml.etree.ElementTree import Element, tostring

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from pydantic import BaseModel
from sqlalchemy import text

from . import __version__, db, report, security, telemetry
from .ai import agent, narrative
from .ingest import ingest, read_any

log = logging.getLogger("loan_risk.api")
DATA_FILE = Path(os.getenv("DATA_FILE", "data/loans.csv"))
STATE: dict[str, Any] = {}


def run_batch(source: Path = DATA_FILE) -> dict[str, int]:
    engine = STATE["engine"]
    db.create_schema(engine)
    result = ingest(read_any(source))
    db.load(engine, result, str(source))
    rep = report.build_report(engine)
    STATE["report"] = rep
    telemetry.PORTFOLIO_EL.set(rep["summary"]["total_expected_loss"])
    telemetry.PORTFOLIO_LOANS.set(rep["summary"]["loan_count"])
    telemetry.REJECTED.set(len(result.rejections))
    telemetry.log_event(
        log,
        "batch complete",
        source=str(source),
        loaded=len(result.loans),
        rejected=len(result.rejections),
    )
    return {"read": result.total, "loaded": len(result.loans), "rejected": len(result.rejections)}


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    telemetry.configure_logging(os.getenv("LOG_LEVEL", "INFO"))
    security.seed_directory()
    STATE["engine"] = db.get_engine()
    run_batch()
    yield
    STATE["engine"].dispose()


app = FastAPI(
    title="Loan Risk Reporter API",
    version=__version__,
    description="Expected-loss analytics, control exceptions and an AI risk analyst.",
    lifespan=lifespan,
    openapi_tags=[
        {"name": "operations", "description": "Health, readiness and metrics"},
        {"name": "portfolio", "description": "Portfolio analytics"},
        {"name": "controls", "description": "Control exceptions"},
        {"name": "ai", "description": "AI analyst (LLM with guardrails, rules fallback)"},
        {"name": "identity", "description": "Token issuance and SCIM 2.0 provisioning"},
    ],
)
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["GET", "POST"], allow_headers=["*"]
)


@app.middleware("http")
async def access_log(request: Request, call_next):
    rid = request.headers.get("x-request-id", uuid.uuid4().hex[:12])
    start = time.perf_counter()
    status_code = 500
    try:
        response = await call_next(request)
        status_code = response.status_code
        response.headers["x-request-id"] = rid
        return response
    finally:
        elapsed = time.perf_counter() - start
        route = request.scope.get("route")
        path = getattr(route, "path", request.url.path)
        telemetry.REQUESTS.labels(request.method, path, str(status_code)).inc()
        telemetry.LATENCY.labels(path).observe(elapsed)
        telemetry.log_event(
            log,
            "request",
            request_id=rid,
            method=request.method,
            path=path,
            status=status_code,
            latency_ms=round(elapsed * 1000, 2),
        )


# ---------------------------------------------------------------- helpers
def _xml(tag: str, data: Any) -> Element:
    node = Element(tag)
    if isinstance(data, dict):
        for k, v in data.items():
            node.append(_xml(k, v))
    elif isinstance(data, list):
        for item in data:
            node.append(_xml("item", item))
    else:
        node.text = "" if data is None else str(data)
    return node


def respond(data: Any, request: Request, fmt: str | None, root: str = "response") -> Any:
    wants_xml = fmt == "xml" or "application/xml" in request.headers.get("accept", "")
    if wants_xml:
        body = b'<?xml version="1.0" encoding="UTF-8"?>' + tostring(_xml(root, data))
        return Response(body, media_type="application/xml")
    return data


Fmt = Annotated[str | None, Query(alias="format", pattern="^(json|xml)$")]
Viewer = Annotated[dict, Depends(security.require("viewer"))]
Analyst = Annotated[dict, Depends(security.require("analyst"))]
Admin = Annotated[dict, Depends(security.require("admin"))]


# ---------------------------------------------------------------- operations
@app.get("/health", tags=["operations"])
def health() -> dict[str, str]:
    return {"status": "ok", "version": __version__}


@app.get("/ready", tags=["operations"])
def ready() -> dict[str, Any]:
    try:
        with STATE["engine"].connect() as conn:
            loans = conn.execute(text("SELECT COUNT(*) FROM loans")).scalar_one()
    except Exception as exc:  # readiness must never raise
        raise HTTPException(503, f"database not ready: {exc}") from exc
    if not loans:
        raise HTTPException(503, "no loans loaded")
    return {"status": "ready", "loans": loans}


@app.get("/metrics", tags=["operations"], include_in_schema=False)
def metrics() -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


# ---------------------------------------------------------------- portfolio
@app.get("/api/v1/portfolio/summary", tags=["portfolio"])
def summary(request: Request, _: Viewer, fmt: Fmt = None) -> Any:
    return respond(STATE["report"]["summary"], request, fmt, "summary")


@app.get("/api/v1/portfolio/report", tags=["portfolio"])
def full_report(request: Request, _: Viewer, fmt: Fmt = None) -> Any:
    return respond(STATE["report"], request, fmt, "report")


@app.get("/api/v1/portfolio/by/{dimension}", tags=["portfolio"])
def breakdown(dimension: str, request: Request, _: Viewer, fmt: Fmt = None) -> Any:
    key = {"rating": "by_rating", "borrower_type": "by_borrower_type", "province": "by_province"}
    if dimension not in key:
        raise HTTPException(404, f"unknown dimension '{dimension}'")
    return respond(STATE["report"][key[dimension]], request, fmt, dimension)


@app.get("/api/v1/loans", tags=["portfolio"])
def list_loans(
    request: Request,
    _: Analyst,
    rating: Annotated[str | None, Query(pattern="^[A-E]$")] = None,
    band: Annotated[str | None, Query(pattern="^(Low|Moderate|Elevated|High)$")] = None,
    limit: Annotated[int, Query(ge=1, le=500)] = 50,
    fmt: Fmt = None,
) -> Any:
    sql = "SELECT * FROM loans WHERE 1=1"
    params: dict[str, Any] = {"limit": limit}
    if rating:
        sql += " AND risk_rating = :rating"
        params["rating"] = rating
    if band:
        sql += " AND risk_band = :band"
        params["band"] = band
    rows = db.query(STATE["engine"], sql + " ORDER BY expected_loss DESC LIMIT :limit", **params)
    return respond([{k: str(v) for k, v in r.items()} for r in rows], request, fmt, "loans")


@app.get("/api/v1/loans/{loan_id}", tags=["portfolio"])
def get_loan(loan_id: str, request: Request, _: Analyst, fmt: Fmt = None) -> Any:
    rows = db.query(STATE["engine"], "SELECT * FROM loans WHERE loan_id = :id", id=loan_id)
    if not rows:
        raise HTTPException(404, "loan not found")
    return respond({k: str(v) for k, v in rows[0].items()}, request, fmt, "loan")


# ---------------------------------------------------------------- controls
@app.get("/api/v1/exceptions", tags=["controls"])
def exceptions(request: Request, _: Analyst, fmt: Fmt = None) -> Any:
    over = db.query(
        STATE["engine"],
        "SELECT loan_id, borrower_id, balance, credit_limit FROM loans WHERE over_limit",
    )
    data = {
        "concentration_breaches": [c for c in STATE["report"]["concentration"] if c["breach"]],
        "over_limit": [{k: str(v) for k, v in r.items()} for r in over],
        "rejections": STATE["report"]["rejections"],
    }
    return respond(data, request, fmt, "exceptions")


@app.post("/api/v1/batch/run", tags=["controls"])
def rerun_batch(_: Admin) -> dict[str, int]:
    return run_batch()


# ---------------------------------------------------------------- AI
class Question(BaseModel):
    question: str


@app.get("/api/v1/ai/narrative", tags=["ai"])
def ai_narrative(_: Viewer) -> dict[str, Any]:
    return narrative.generate(STATE["report"])


@app.post("/api/v1/ai/ask", tags=["ai"])
def ai_ask(body: Question, _: Analyst) -> dict[str, Any]:
    return agent.ask(body.question[:500], STATE["report"])


# ---------------------------------------------------------------- identity
class TokenRequest(BaseModel):
    username: str


@app.post("/auth/token", tags=["identity"])
def token(body: TokenRequest) -> dict[str, str]:
    """Development sign-in. In production the identity provider issues tokens instead."""
    if os.getenv("AUTH_DEV_LOGIN", "1") != "1":
        raise HTTPException(404, "not available")
    return {"access_token": security.issue_token(body.username), "token_type": "bearer"}


@app.get("/scim/v2/Users", tags=["identity"])
def scim_list(_: Admin) -> dict[str, Any]:
    users = [u.model_dump() for u in security.DIRECTORY.values()]
    return {
        "schemas": ["urn:ietf:params:scim:api:messages:2.0:ListResponse"],
        "totalResults": len(users),
        "Resources": users,
    }


@app.post("/scim/v2/Users", tags=["identity"], status_code=201)
def scim_create(user: security.ScimUser, _: Admin) -> security.ScimUser:
    if user.userName in security.DIRECTORY:
        raise HTTPException(409, "userName already exists")
    security.DIRECTORY[user.userName] = user
    return user


@app.patch("/scim/v2/Users/{user_id}", tags=["identity"])
def scim_patch(user_id: str, body: dict[str, Any], _: Admin) -> security.ScimUser:
    user = next((u for u in security.DIRECTORY.values() if u.id == user_id), None)
    if user is None:
        raise HTTPException(404, "user not found")
    for op in body.get("Operations", []):
        if op.get("op", "").lower() == "replace" and "active" in (op.get("value") or {}):
            user.active = bool(op["value"]["active"])
    return user
