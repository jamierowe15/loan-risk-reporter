"""Run a CA-7-style job network: dependency order, condition codes, held successors.

python3 tools/ca7_sim.py schedule/ca7-jobflow.yaml            # run the network
python3 tools/ca7_sim.py schedule/ca7-jobflow.yaml --mermaid  # print the flow chart
"""

from __future__ import annotations

import json
import shlex
import subprocess
import sys
import time
from datetime import UTC, datetime
from graphlib import CycleError, TopologicalSorter
from pathlib import Path

import yaml


def load(path: Path) -> dict:
    net = yaml.safe_load(path.read_text())
    names = {j["name"] for j in net["jobs"]}
    for j in net["jobs"]:
        missing = set(j.get("requires", [])) - names
        if missing:
            undefined = ", ".join(sorted(missing))
            sys.exit(f"CA7-E001 {j['name']} requires undefined job(s): {undefined}")
    return net


def order(net: dict) -> list[str]:
    graph = {j["name"]: set(j.get("requires", [])) for j in net["jobs"]}
    try:
        return list(TopologicalSorter(graph).static_order())
    except CycleError as exc:
        sys.exit(f"CA7-E002 job network has a cycle: {exc.args[1]}")


def mermaid(net: dict) -> str:
    lines = ["flowchart LR"]
    for j in net["jobs"]:
        lines.append(f'  {j["name"]}["{j["name"]}<br/><small>{j["description"]}</small>"]')
        for r in j.get("requires", []):
            lines.append(f"  {r} --> {j['name']}")
    return "\n".join(lines)


def run(net: dict, cwd: Path) -> int:
    jobs = {j["name"]: j for j in net["jobs"]}
    status: dict[str, dict] = {}
    maxcc = net.get("maxcc", 4)
    print(f"CA7-I000 NETWORK {net['network']} STARTED {datetime.now(UTC):%Y-%m-%d %H:%M:%S}Z")
    for name in order(net):
        job = jobs[name]
        held = [r for r in job.get("requires", []) if status[r]["state"] != "COMPLETE"]
        if held:
            status[name] = {"state": "HELD", "rc": None, "reason": f"predecessor {held[0]} failed"}
            print(f"CA7-W100 {name:<8} HELD     (predecessor {held[0]} not complete)")
            continue
        start = time.perf_counter()
        proc = subprocess.run(
            shlex.split(job["command"]), cwd=cwd, capture_output=True, text=True, check=False
        )
        rc, secs = proc.returncode, round(time.perf_counter() - start, 2)
        state = "COMPLETE" if rc <= maxcc else "ABENDED"
        status[name] = {
            "state": state,
            "rc": rc,
            "seconds": secs,
            "stdout": proc.stdout[-2000:],
            "stderr": proc.stderr[-2000:],
        }
        print(f"CA7-I200 {name:<8} {state:<8} RC={rc:04d}  {secs:>6}s  {job['description']}")
        for line in proc.stdout.strip().splitlines()[-4:]:
            print(f"           | {line}")
        if state == "ABENDED" and proc.stderr:
            print("           ! " + proc.stderr.strip().splitlines()[-1])
    (cwd / "work").mkdir(exist_ok=True)
    log = json.dumps(status, indent=2)
    (cwd / "work" / "CA7.LOG.json").write_text(log)
    # The log is only complete once the last job ends, so it is published here, not by LRRRPT.
    published = cwd / ".." / "out" / "mainframe"
    if published.is_dir():
        (published / "CA7.LOG.json").write_text(log)
    failed = [n for n, s in status.items() if s["state"] != "COMPLETE"]
    print(
        f"CA7-I999 NETWORK {net['network']} ENDED - "
        f"{'ALL JOBS COMPLETE' if not failed else 'NOT COMPLETE: ' + ', '.join(failed)}"
    )
    return 0 if not failed else 8


def main() -> int:
    path = Path(sys.argv[1])
    net = load(path)
    if "--mermaid" in sys.argv:
        print(mermaid(net))
        return 0
    return run(net, path.parent.parent)


if __name__ == "__main__":
    sys.exit(main())
