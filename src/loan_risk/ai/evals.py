# SPDX-License-Identifier: MIT
"""Evaluation suite for the AI features - run in CI on every change.

Each case checks the agent called the right tools and that its answer passes guardrails.
Results are written to JSON and shown on the dashboard's AI page.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from . import agent, guardrails, narrative
from .client import LLMClient

CASES: list[dict[str, Any]] = [
    {"q": "What is the total expected loss of the portfolio?", "expect": {"get_portfolio_summary"}},
    {"q": "Which rating grade drives the most loss?", "expect": {"get_breakdown"}},
    {"q": "Show me the riskiest loans", "expect": {"get_top_exposures"}},
    {
        "q": "Are there any concentration breaches or control exceptions?",
        "expect": {"get_exceptions"},
    },
    {"q": "How does expected loss split by province?", "expect": {"get_breakdown"}},
    {"q": "Compare retail and commercial segments", "expect": {"get_breakdown"}},
]


def run(report: dict[str, Any], client: LLMClient | None = None) -> dict[str, Any]:
    client = client or LLMClient()
    results = []
    for case in CASES:
        out = agent.ask(case["q"], report, client)
        called = {t["tool"] for t in out["trace"]}
        facts = [report]
        verdict = guardrails.check(out["answer"], facts)
        results.append(
            {
                "question": case["q"],
                "source": out["source"],
                "tools": sorted(called),
                "tool_selection_ok": case["expect"] <= called,
                "grounded": verdict.ok,
                "problems": verdict.problems,
                "answer": out["answer"],
            }
        )
    story = narrative.generate(report, client)
    passed = sum(r["tool_selection_ok"] and r["grounded"] for r in results)
    return {
        "cases": results,
        "passed": passed,
        "total": len(results),
        "narrative": story,
        "llm_used": any(r["source"] == "llm" for r in results) or story["source"] == "llm",
    }


def main(report_path: str = "out/risk_report.json", out_path: str = "out/ai_evals.json") -> int:
    """Gate on the deterministic baseline; report (but do not gate on) the live model's score.

    A live model can legitimately choose a different tool from the one a case expects, so its
    score is tracked as a quality signal. The rules-based baseline must always pass in full,
    because that is what users get whenever the model is unavailable or fails a guardrail.
    """
    report = json.loads(Path(report_path).read_text())
    result = run(report)
    baseline = run(report, LLMClient(token=""))
    result["baseline_passed"] = baseline["passed"]
    Path(out_path).write_text(json.dumps(result, indent=2))
    print(
        f"AI evals: {result['passed']}/{result['total']} passed (llm_used={result['llm_used']}); "
        f"rules baseline {baseline['passed']}/{baseline['total']}"
    )
    for c in result["cases"]:
        mark = "PASS" if c["tool_selection_ok"] and c["grounded"] else "FAIL"
        print(f"  [{mark}] {c['question']}  -> {', '.join(c['tools'])} ({c['source']})")
    if any(not c["grounded"] for c in result["cases"]):
        print("::error::an answer shown to users was not grounded in the data")
        return 1
    return 0 if baseline["passed"] == baseline["total"] else 1
