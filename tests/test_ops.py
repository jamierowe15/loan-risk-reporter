# SPDX-License-Identifier: MIT
import json
import socket
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from loan_risk.ops import health, itsm, logs, netcheck


def test_itil_priority_matrix():
    assert itsm.priority(1, 1) == 1 and itsm.priority(3, 3) == 5 and itsm.priority(2, 2) == 3


def test_incident_servicenow_shape():
    inc = itsm.Incident("API down", "probe failed", impact=1, urgency=1)
    d = inc.to_servicenow()
    assert d["priority"] == "1 - Critical" and d["response_sla_minutes"] == 15


def test_change_gate():
    bad = itsm.ChangeRequest("x", "emergency", "low", "", "", "")
    assert len(bad.gate()) == 4
    good = itsm.ChangeRequest(
        "Upgrade API",
        "normal",
        "moderate",
        "Deploy v2 via rolling update",
        "Roll back to previous image tag",
        "Smoke tests + synthetic probes",
    )
    assert good.gate() == []


def test_error_budget():
    b = health.error_budget([True] * 995 + [False] * 5)
    assert b["availability"] == 0.995 and b["error_budget_remaining"] == 0.0
    assert health.error_budget([True] * 100)["error_budget_remaining"] == 1.0


@pytest.fixture
def http_server():
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200 if self.path == "/ok" else 500)
            self.end_headers()

        def log_message(self, *a):
            pass

    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_port}"
    srv.shutdown()


def test_health_run_opens_incident_on_failure(http_server, tmp_path):
    status = health.run(
        {"api": f"{http_server}/ok", "worker": f"{http_server}/bad"}, tmp_path / "h.json"
    )
    assert status["overall"] == "degraded"
    assert status["incident"]["priority"] == "2 - High"


def test_log_analysis():
    lines = [
        json.dumps({"msg": "request", "path": "/a", "status": s, "latency_ms": ms, "level": "INFO"})
        for s, ms in [(200, 5), (200, 7), (500, 40), (200, 9)]
    ]
    r = logs.analyse(logs.parse([*lines, "not json"]))
    assert r["requests"] == 4 and r["error_rate"] == 0.25 and r["by_path"]["/a"]["max_ms"] == 40


def test_netcheck_layers(http_server):
    ok = netcheck.check(http_server)
    assert ok["healthy"] and [h["layer"] for h in ok["hops"]] == ["DNS", "TCP"]
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    down = netcheck.check(f"http://127.0.0.1:{port}")
    assert down["failed_layer"] == "TCP"
