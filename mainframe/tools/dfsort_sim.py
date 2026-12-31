# SPDX-License-Identifier: MIT
"""A small DFSORT / ICETOOL interpreter for running the batch track off the mainframe.

Supports the control statements the jobs use - the same cards run unchanged on z/OS:

  OPTION EQUALS
  SORT FIELDS=(p,l,CH,A|D[,p,l,CH,A|D...])
  INCLUDE COND=(p,l,CH,EQ|NE,C'x'[,AND|OR,...])
  OMIT COND=(...)
  ICETOOL: OCCUR FROM(dd) LIST(dd) ON(p,l,CH) ON(VALCNT)

Usage:
  dfsort_sim.py sort   --sysin CARDS --sortin IN --sortout OUT [--lrecl 80]
  dfsort_sim.py occur  --sortin IN --list OUT --on p,l [--lrecl 80]
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

FIELD = re.compile(r"(\d+),(\d+),CH,([AD])")
COND = re.compile(r"(\d+),(\d+),CH,(EQ|NE|GT|LT|GE|LE),C'([^']*)'")


def read_cards(path: Path) -> str:
    """Join control cards: columns 2-71, '*' in column 1 is a comment."""
    out = []
    for line in path.read_text().splitlines():
        if line.startswith("*") or not line.strip():
            continue
        out.append(line[1:71].strip())
    return " ".join(out)


def records(path: Path, lrecl: int) -> list[bytes]:
    data = path.read_bytes()
    if len(data) % lrecl:
        sys.exit(f"ICE043A INVALID DATA SET ATTRIBUTES: {path} not a multiple of LRECL {lrecl}")
    return [data[i : i + lrecl] for i in range(0, len(data), lrecl)]


def _test(rec: bytes, p: int, length: int, op: str, const: str) -> bool:
    field = rec[p - 1 : p - 1 + length].decode()
    const = const.ljust(length)[:length]
    return {
        "EQ": field == const,
        "NE": field != const,
        "GT": field > const,
        "LT": field < const,
        "GE": field >= const,
        "LE": field <= const,
    }[op]


def build_filter(cards: str):  # type: ignore[no-untyped-def]
    m = re.search(r"(INCLUDE|OMIT)\s+COND=\((.*?)\)(?:\s|$)", cards)
    if not m:
        return lambda rec: True
    kind, body = m.groups()
    tests = COND.findall(body)
    joins = re.findall(r"C'[^']*',(AND|OR)", body)

    def keep(rec: bytes) -> bool:
        result = _test(rec, int(tests[0][0]), int(tests[0][1]), tests[0][2], tests[0][3])
        for join, t in zip(joins, tests[1:], strict=False):
            r = _test(rec, int(t[0]), int(t[1]), t[2], t[3])
            result = (result and r) if join == "AND" else (result or r)
        return result if kind == "INCLUDE" else not result

    return keep


def sort(cards: str, recs: list[bytes]) -> list[bytes]:
    recs = [r for r in recs if build_filter(cards)(r)]
    m = re.search(r"SORT\s+FIELDS=\((.*?)\)", cards)
    if not m or m.group(1).upper() == "COPY":
        return recs
    # Apply keys right-to-left with a stable sort => multi-key sort with EQUALS semantics
    for p, length, order in reversed(FIELD.findall(m.group(1))):
        s, e = int(p) - 1, int(p) - 1 + int(length)
        recs.sort(key=lambda r, s=s, e=e: r[s:e], reverse=(order == "D"))
    return recs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["sort", "occur"])
    ap.add_argument("--sysin", type=Path)
    ap.add_argument("--sortin", type=Path, required=True)
    ap.add_argument("--sortout", type=Path)
    ap.add_argument("--list", type=Path)
    ap.add_argument("--on")
    ap.add_argument("--lrecl", type=int, default=80)
    a = ap.parse_args()

    recs = records(a.sortin, a.lrecl)
    if a.mode == "sort":
        cards = read_cards(a.sysin)
        out = sort(cards, recs)
        a.sortout.write_bytes(b"".join(out))
        print(f"ICE054I 0 RECORDS - IN: {len(recs)}, OUT: {len(out)}")
        return 0
    p, length = (int(x) for x in a.on.split(","))
    counts = Counter(r[p - 1 : p - 1 + length].decode() for r in recs)
    lines = ["VALUE      VALCNT"] + [f"{k:<10} {v:>6}" for k, v in sorted(counts.items())]
    a.list.write_text("\n".join(lines) + "\n")
    print("ICE602I 0 OPERATION RETURN CODE:  00")
    return 0


if __name__ == "__main__":
    sys.exit(main())
