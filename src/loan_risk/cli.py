# SPDX-License-Identifier: MIT
"""Command-line entry point: `lrr <command>`."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import db, report


def cmd_batch(a: argparse.Namespace) -> int:
    from .ingest import ingest, read_any

    engine = db.get_engine(a.database)
    db.create_schema(engine)
    result = ingest(read_any(Path(a.source)))
    db.load(engine, result, a.source)
    rep = report.build_report(engine)
    report.write(rep, Path(a.out))
    s = rep["summary"]
    print(
        f"read={result.total} loaded={len(result.loans)} rejected={len(result.rejections)} "
        f"EL=${s['total_expected_loss']:,.2f} EAD=${s['total_ead']:,.2f}"
    )
    return 0


def cmd_narrative(a: argparse.Namespace) -> int:
    from .ai import narrative

    rep = json.loads(Path(a.report).read_text())
    out = narrative.generate(rep)
    Path(a.out).write_text(json.dumps(out, indent=2))
    print(f"[{out['source']}] {out['text']}")
    return 0


def cmd_evals(a: argparse.Namespace) -> int:
    from .ai import evals

    return evals.main(a.report, a.out)


def cmd_ask(a: argparse.Namespace) -> int:
    from .ai import agent

    rep = json.loads(Path(a.report).read_text())
    out = agent.ask(a.question, rep)
    print(json.dumps(out, indent=2))
    return 0


def cmd_serve(a: argparse.Namespace) -> int:
    import uvicorn

    uvicorn.run("loan_risk.api:app", host=a.host, port=a.port, log_config=None)
    return 0


def cmd_health(a: argparse.Namespace) -> int:
    from .ops import health

    targets = dict(t.split("=", 1) for t in a.target)
    status = health.run(targets, Path(a.history))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(status, indent=2))
    print(json.dumps({k: status[k] for k in ("overall", "slo")}, indent=2))
    return 0 if status["overall"] == "operational" else 2


def cmd_logs(a: argparse.Namespace) -> int:
    from .ops import logs

    result = logs.analyse(logs.parse(Path(a.file).read_text().splitlines()))
    if a.out:
        Path(a.out).write_text(json.dumps(result, indent=2))
    print(json.dumps({k: v for k, v in result.items() if k != "warnings"}, indent=2))
    return 0


def cmd_netcheck(a: argparse.Namespace) -> int:
    from .ops import netcheck

    results = [netcheck.check(u) for u in a.url]
    if a.out:
        Path(a.out).write_text(json.dumps(results, indent=2))
    for r in results:
        hops = " -> ".join(
            f"{h['layer']} {'ok' if h['ok'] else 'FAIL'} {h['ms']}ms"
            for h in r["hops"]  # type: ignore[attr-defined]
        )
        print(f"{r['url']}: {hops}")
    return 0 if all(bool(r["healthy"]) for r in results) else 3


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="lrr", description="Loan Risk Reporter")
    sub = p.add_subparsers(dest="cmd", required=True)

    b = sub.add_parser("batch", help="ingest a loan file, load the database, write the report")
    b.add_argument("--source", default="data/loans.csv")
    b.add_argument("--out", default="out")
    b.add_argument(
        "--database", default=None, help="SQLAlchemy URL (default: $DATABASE_URL or SQLite)"
    )
    b.set_defaults(fn=cmd_batch)

    n = sub.add_parser("narrative", help="AI committee summary")
    n.add_argument("--report", default="out/risk_report.json")
    n.add_argument("--out", default="out/narrative.json")
    n.set_defaults(fn=cmd_narrative)

    e = sub.add_parser("evals", help="run the AI evaluation suite")
    e.add_argument("--report", default="out/risk_report.json")
    e.add_argument("--out", default="out/ai_evals.json")
    e.set_defaults(fn=cmd_evals)

    q = sub.add_parser("ask", help="ask the operations agent a question")
    q.add_argument("question")
    q.add_argument("--report", default="out/risk_report.json")
    q.set_defaults(fn=cmd_ask)

    s = sub.add_parser("serve", help="run the REST API")
    s.add_argument("--host", default="127.0.0.1")
    s.add_argument("--port", type=int, default=8000)
    s.set_defaults(fn=cmd_serve)

    h = sub.add_parser("health", help="state-of-health probes and SLO")
    h.add_argument("--target", action="append", required=True, help="name=url (repeatable)")
    h.add_argument("--history", default="out/health_history.json")
    h.add_argument("--out", default="out/status.json")
    h.set_defaults(fn=cmd_health)

    lg = sub.add_parser("logs", help="analyse structured API logs")
    lg.add_argument("file")
    lg.add_argument("--out")
    lg.set_defaults(fn=cmd_logs)

    nc = sub.add_parser("netcheck", help="DNS/TCP/TLS path diagnostics")
    nc.add_argument("url", nargs="+")
    nc.add_argument("--out")
    nc.set_defaults(fn=cmd_netcheck)

    args = p.parse_args(argv)
    return int(args.fn(args))


if __name__ == "__main__":
    sys.exit(main())
