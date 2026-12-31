# SPDX-License-Identifier: MIT
"""Committee narrative: LLM-written when available and verified, rules-based otherwise."""

from __future__ import annotations

import json
from importlib import resources
from typing import Any

from . import guardrails
from .client import LLMClient, LLMUnavailable


def _prompt(name: str) -> str:
    return resources.files("loan_risk.ai").joinpath(f"prompts/{name}").read_text(encoding="utf-8")


def compact(report: dict[str, Any]) -> dict[str, Any]:
    """Only the facts the model needs - smaller prompt, fewer chances to wander."""
    return {k: report[k] for k in ("summary", "by_rating", "concentration", "rejections")} | {
        "top_exposures": report["top_exposures"][:5]
    }


def rules_narrative(report: dict[str, Any]) -> str:
    s = report["summary"]
    worst = max(report["by_rating"], key=lambda r: r["expected_loss"])
    breaches = [c for c in report["concentration"] if c["breach"]]
    lines = [
        f"- Expected loss is **${s['total_expected_loss']:,.0f}** on ${s['total_ead']:,.0f} of "
        f"exposure, an EL rate of {s['el_rate']:.2%} across {s['loan_count']} loans.",
        f"- Rating {worst['risk_rating']} is the largest driver at "
        f"${worst['expected_loss']:,.0f} of expected loss.",
    ]
    for c in breaches:
        lines.append(
            f"- Concentration breach: borrower {c['borrower_id']} holds {c['share']:.1%} of "
            "exposure against a 5% limit."
        )
    if s["over_limit_count"]:
        lines.append(f"- {s['over_limit_count']} loans are drawn above their approved limit.")
    rejected = sum(r["occurrences"] for r in report["rejections"])
    if rejected:
        lines.append(f"- {rejected} incoming records failed validation and were held back.")
    return "\n".join(lines)


def generate(report: dict[str, Any], client: LLMClient | None = None) -> dict[str, Any]:
    client = client or LLMClient()
    facts = compact(report)
    if client.available():
        try:
            msg = client.chat(
                [
                    {"role": "system", "content": _prompt("narrative.system.md")},
                    {
                        "role": "user",
                        "content": _prompt("narrative.user.md").replace(
                            "{report_json}", json.dumps(facts, indent=1)
                        ),
                    },
                ]
            )
            text = (msg.get("content") or "").strip()
            verdict = guardrails.check(text, facts)
            if verdict.ok:
                return {"source": "llm", "model": client.model, "text": text, "guardrails": []}
            return {
                "source": "rules",
                "model": client.model,
                "text": rules_narrative(report),
                "guardrails": verdict.problems,
                "note": "LLM output failed guardrails; rules-based summary shown instead.",
            }
        except LLMUnavailable as exc:
            return {"source": "rules", "text": rules_narrative(report), "note": str(exc)}
    return {"source": "rules", "text": rules_narrative(report), "note": "LLM not configured"}
