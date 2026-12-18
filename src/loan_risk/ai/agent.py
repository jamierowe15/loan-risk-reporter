"""Tool-using operations agent.

The model may only answer from tool results (portfolio summary, breakdowns, exposures,
control exceptions). Each run returns a trace of the tools it called, so every answer is
auditable. Without an LLM a keyword planner picks the tools and a template writes the answer.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from importlib import resources
from typing import Any

from . import guardrails
from .client import LLMClient, LLMUnavailable

Report = dict[str, Any]

TOOLS_SPEC: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "get_portfolio_summary",
            "description": (
                "Totals: loan count, balance, EAD, expected loss, EL rate, over-limit count."
            ),
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_breakdown",
            "description": "Expected loss and EAD grouped by a dimension.",
            "parameters": {
                "type": "object",
                "properties": {
                    "dimension": {"type": "string", "enum": ["rating", "borrower_type", "province"]}
                },
                "required": ["dimension"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_top_exposures",
            "description": "Loans with the highest expected loss.",
            "parameters": {
                "type": "object",
                "properties": {"n": {"type": "integer", "minimum": 1, "maximum": 10}},
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_exceptions",
            "description": (
                "Control exceptions: concentration breaches, over-limit loans, rejected records."
            ),
            "parameters": {"type": "object", "properties": {}},
        },
    },
]


def make_tools(report: Report) -> dict[str, Callable[..., Any]]:
    dims = {"rating": "by_rating", "borrower_type": "by_borrower_type", "province": "by_province"}

    def get_portfolio_summary() -> Any:
        return report["summary"]

    def get_breakdown(dimension: str = "rating") -> Any:
        return report[dims.get(dimension, "by_rating")]

    def get_top_exposures(n: int = 5) -> Any:
        return report["top_exposures"][: max(1, min(int(n), 10))]

    def get_exceptions() -> dict[str, Any]:
        return {
            "concentration_breaches": [c for c in report["concentration"] if c["breach"]],
            "over_limit_count": report["summary"]["over_limit_count"],
            "rejections": report["rejections"],
        }

    return {
        "get_portfolio_summary": get_portfolio_summary,
        "get_breakdown": get_breakdown,
        "get_top_exposures": get_top_exposures,
        "get_exceptions": get_exceptions,
    }


def plan(question: str) -> list[tuple[str, dict[str, Any]]]:
    """Deterministic planner used when no LLM is available (and as a baseline in evals)."""
    q = question.lower()
    steps: list[tuple[str, dict[str, Any]]] = []
    if any(w in q for w in ("rating", "grade")):
        steps.append(("get_breakdown", {"dimension": "rating"}))
    if any(w in q for w in ("province", "region", "ontario", "quebec")):
        steps.append(("get_breakdown", {"dimension": "province"}))
    if any(w in q for w in ("retail", "commercial", "small business", "segment", "borrower type")):
        steps.append(("get_breakdown", {"dimension": "borrower_type"}))
    if any(w in q for w in ("largest", "biggest", "top", "riskiest", "highest")):
        steps.append(("get_top_exposures", {"n": 5}))
    if any(w in q for w in ("exception", "breach", "concentration", "limit", "reject", "control")):
        steps.append(("get_exceptions", {}))
    if not steps or any(w in q for w in ("total", "overall", "summary", "how much", "portfolio")):
        steps.insert(0, ("get_portfolio_summary", {}))
    return steps


def _template_answer(results: list[tuple[str, Any]]) -> str:
    parts: list[str] = []
    for name, data in results:
        if name == "get_portfolio_summary":
            parts.append(
                f"Total expected loss is ${data['total_expected_loss']:,.0f} on "
                f"${data['total_ead']:,.0f} EAD ({data['el_rate']:.2%}) across "
                f"{data['loan_count']} loans."
            )
        elif name == "get_breakdown":
            key = next(k for k in data[0] if k not in ("loan_count", "ead", "expected_loss"))
            top = max(data, key=lambda r: r["expected_loss"])
            parts.append(
                f"By {key.replace('_', ' ')}, {top[key]} carries the most expected loss "
                f"(${top['expected_loss']:,.0f})."
            )
        elif name == "get_top_exposures":
            ids = ", ".join(f"{r['loan_id']} (${r['expected_loss']:,.0f})" for r in data[:3])
            parts.append(f"Largest expected losses: {ids}.")
        elif name == "get_exceptions":
            b = data["concentration_breaches"]
            parts.append(
                f"{len(b)} concentration breach(es)"
                + (f" ({', '.join(c['borrower_id'] for c in b)})" if b else "")
                + f", {data['over_limit_count']} over-limit loans and "
                f"{sum(r['occurrences'] for r in data['rejections'])} rejected records."
            )
    return " ".join(parts)


def ask(
    question: str, report: Report, client: LLMClient | None = None, max_steps: int = 5
) -> dict[str, Any]:
    client = client or LLMClient()
    tools = make_tools(report)
    trace: list[dict[str, Any]] = []

    if client.available():
        system = resources.files("loan_risk.ai").joinpath("prompts/agent.system.md").read_text()
        messages: list[dict[str, Any]] = [
            {"role": "system", "content": system},
            {"role": "user", "content": question},
        ]
        gathered: list[Any] = []
        try:
            for _ in range(max_steps):
                msg = client.chat(messages, tools=TOOLS_SPEC)
                calls = msg.get("tool_calls") or []
                if not calls:
                    answer = (msg.get("content") or "").strip()
                    verdict = guardrails.check(answer, gathered)
                    if verdict.ok and trace:
                        return {
                            "answer": answer,
                            "source": "llm",
                            "model": client.model,
                            "trace": trace,
                        }
                    break
                messages.append(msg)
                for call in calls:
                    name = call["function"]["name"]
                    args = json.loads(call["function"].get("arguments") or "{}")
                    result = tools[name](**args) if name in tools else {"error": "unknown tool"}
                    gathered.append(result)
                    trace.append({"tool": name, "args": args})
                    messages.append(
                        {"role": "tool", "tool_call_id": call["id"], "content": json.dumps(result)}
                    )
        except (LLMUnavailable, KeyError, json.JSONDecodeError):
            pass
        trace = []

    results = []
    for name, args in plan(question):
        results.append((name, tools[name](**args)))
        trace.append({"tool": name, "args": args})
    return {"answer": _template_answer(results), "source": "rules", "trace": trace}
