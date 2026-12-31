# SPDX-License-Identifier: MIT
"""Capture dashboard screenshots from the built site for the README and social preview.

python scripts/screenshots.py site [--chrome /path/to/chrome]
"""

from __future__ import annotations

import argparse
import functools
import http.server
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

SHOTS = [
    ("dashboard-overview", "/#overview", "light"),
    ("dashboard-overview-dark", "/#overview", "dark"),
    ("dashboard-controls", "/#controls", "light"),
    ("dashboard-mainframe", "/#mainframe-batch", "dark"),
    ("dashboard-resilience", "/#resilience", "light"),
    ("dashboard-ai", "/#ai-analyst", "light"),
    ("ops-console", "/console/", "dark"),
]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("site", type=Path)
    ap.add_argument("--chrome")
    a = ap.parse_args()
    out = a.site / "screenshots"
    out.mkdir(exist_ok=True)

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args: object) -> None:
            pass

    handler = functools.partial(Quiet, directory=str(a.site))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}"
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=a.chrome) if a.chrome else p.chromium.launch()
        for name, path, theme in SHOTS:
            page = browser.new_page(
                viewport={"width": 1440, "height": 1000}, device_scale_factor=1, color_scheme=theme
            )
            page.add_init_script(
                f"try {{ localStorage.setItem('lrr-theme', '{theme}') }} catch (e) {{}}"
            )
            page.goto(base + path, wait_until="networkidle")
            page.wait_for_timeout(900)
            page.screenshot(path=str(out / f"{name}.png"))
            page.close()
            print("captured", name)
        browser.close()
    server.shutdown()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
