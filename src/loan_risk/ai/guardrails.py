# SPDX-License-Identifier: MIT
"""Output guardrails: an LLM answer is only shown if every figure and ID it cites is real."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

MONEY = re.compile(r"\$\s?([\d,]+(?:\.\d+)?)\s*(million|m|k|thousand|billion|bn)?\b", re.I)
IDS = re.compile(r"\b[LB]\d{5}\b")
BANNED = ("guarantee", "will definitely", "risk-free", "you should buy", "you should sell")
SCALE = {"k": 1e3, "thousand": 1e3, "m": 1e6, "million": 1e6, "bn": 1e9, "billion": 1e9}
MAX_WORDS = 220


@dataclass
class Verdict:
    ok: bool
    problems: list[str] = field(default_factory=list)


def _numbers(obj: Any) -> list[float]:
    out: list[float] = []
    if isinstance(obj, dict):
        for v in obj.values():
            out += _numbers(v)
    elif isinstance(obj, list):
        for v in obj:
            out += _numbers(v)
    elif isinstance(obj, (int, float)) and not isinstance(obj, bool):
        out.append(float(obj))
    return out


def _strings(obj: Any) -> set[str]:
    if isinstance(obj, dict):
        return set().union(*(_strings(v) for v in obj.values())) if obj else set()
    if isinstance(obj, list):
        return set().union(*(_strings(v) for v in obj)) if obj else set()
    return {obj} if isinstance(obj, str) else set()


def check(text: str, facts: Any) -> Verdict:
    problems: list[str] = []
    known = _numbers(facts)
    for m in MONEY.finditer(text):
        value = float(m.group(1).replace(",", "")) * SCALE.get((m.group(2) or "").lower(), 1)
        tolerance = max(1.0, value * (0.06 if m.group(2) else 0.005))
        if not any(abs(value - k) <= tolerance for k in known):
            problems.append(f"unsupported figure ${m.group(1)}{m.group(2) or ''}")
    strings = _strings(facts)
    for ident in set(IDS.findall(text)):
        if ident not in strings:
            problems.append(f"unknown identifier {ident}")
    lowered = text.lower()
    problems += [f"banned phrase '{b}'" for b in BANNED if b in lowered]
    if len(text.split()) > MAX_WORDS:
        problems.append(f"too long ({len(text.split())} words)")
    return Verdict(ok=not problems, problems=problems)
