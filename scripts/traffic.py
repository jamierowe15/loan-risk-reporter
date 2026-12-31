# SPDX-License-Identifier: MIT
"""Synthetic traffic for a running API: realistic mix of good, unauthorised and not-found calls.

python scripts/traffic.py http://127.0.0.1:8000 --requests 300
"""

from __future__ import annotations

import argparse
import random

import httpx


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("base")
    ap.add_argument("--requests", type=int, default=300)
    a = ap.parse_args()
    rng = random.Random(7)
    with httpx.Client(base_url=a.base, timeout=10) as c:
        tokens = {
            u: c.post("/auth/token", json={"username": u}).json()["access_token"]
            for u in ("ava.viewer", "sam.analyst")
        }
        viewer = {"Authorization": f"Bearer {tokens['ava.viewer']}"}
        analyst = {"Authorization": f"Bearer {tokens['sam.analyst']}"}
        calls = [
            ("/health", {}),
            ("/ready", {}),
            ("/api/v1/portfolio/summary", viewer),
            ("/api/v1/portfolio/by/rating", viewer),
            ("/api/v1/portfolio/by/province", viewer),
            ("/api/v1/loans?limit=20", analyst),
            ("/api/v1/loans/L00042", analyst),
            ("/api/v1/exceptions", analyst),
            ("/api/v1/portfolio/summary?format=xml", viewer),
            ("/api/v1/loans", viewer),  # 403: viewer lacks analyst role
            ("/api/v1/portfolio/summary", {}),  # 401: no token
            ("/api/v1/loans/L99999", analyst),  # 404: unknown loan
        ]
        weights = [8, 8, 10, 6, 4, 6, 6, 4, 2, 1, 1, 1]
        codes: dict[int, int] = {}
        for _ in range(a.requests):
            path, headers = rng.choices(calls, weights)[0]
            code = c.get(path, headers=headers).status_code
            codes[code] = codes.get(code, 0) + 1
        c.post("/api/v1/ai/ask", json={"question": "Any concentration breaches?"}, headers=analyst)
    print("traffic sent:", dict(sorted(codes.items())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
