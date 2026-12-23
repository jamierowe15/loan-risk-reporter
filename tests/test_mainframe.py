"""Static checks on the mainframe assets plus an end-to-end batch run when GnuCOBOL is present."""

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from loan_risk.ingest import FIXED_LAYOUT, LRECL

MF = Path(__file__).resolve().parents[1] / "mainframe"
sys.path.insert(0, str(MF / "tools"))
import ca7_sim  # noqa: E402
import dfsort_sim  # noqa: E402


def test_copybook_matches_python_layout():
    sizes = []
    for line in (MF / "copybooks" / "LOANREC.cpy").read_text().splitlines():
        if line[6:7] == "*" or "REDEFINES" in line:
            continue
        m = re.search(r"PIC\s+([X9])\((\d+)\)(?:V(9+))?", line)
        if m and "05" in line[:16]:
            sizes.append(int(m.group(2)) + len(m.group(3) or ""))
    assert sum(sizes) == LRECL
    assert sizes[: len(FIXED_LAYOUT)] == [length for _, _, length in FIXED_LAYOUT]


@pytest.mark.parametrize("member", sorted((MF / "jcl").glob("*.jcl")), ids=lambda p: p.name)
def test_jcl_standards(member):
    lines = member.read_text().splitlines()
    assert re.match(r"^//\w{1,8}\s+JOB\s", lines[0]), "first card must be a JOB card"
    assert all(len(c) <= 71 for c in lines if c.startswith("//")), "JCL past column 71"
    steps = re.findall(r"^//(\w+)\s+EXEC\s", "\n".join(lines), re.M)
    assert len(steps) == len(set(steps)), "duplicate step names"
    assert "NOTIFY=&SYSUID" in lines[1]


def test_cobol_dd_names_are_supplied_by_jcl():
    src = (MF / "cobol" / "LNRISK.cbl").read_text()
    dds = set(re.findall(r"ASSIGN TO (\w+)", src))
    jcl = (MF / "jcl" / "LRRBATCH.jcl").read_text()
    step = jcl.split("//STEP030")[1].split("// ENDIF")[0]
    supplied = set(re.findall(r"^//(\w+)\s+DD", step, re.M))
    assert dds <= supplied


def test_cobol_source_columns():
    for f in [*(MF / "cobol").glob("*.cbl"), *(MF / "copybooks").glob("*.cpy")]:
        for n, line in enumerate(f.read_text().splitlines(), 1):
            assert len(line) <= 72 or line[6:7] == "*", f"{f.name}:{n} past column 72"


def test_dfsort_sort_include_and_equals():
    recs = [b"L00002...D", b"L00001...E", b"L00002...A", b"L00003...B"]
    out = dfsort_sim.sort("OPTION EQUALS SORT FIELDS=(1,6,CH,A)", recs)
    assert out == [b"L00001...E", b"L00002...D", b"L00002...A", b"L00003...B"]
    hi = dfsort_sim.sort("INCLUDE COND=(10,1,CH,EQ,C'D',OR,10,1,CH,EQ,C'E')", recs)
    assert len(hi) == 2


def test_ca7_network_is_a_valid_dag():
    net = ca7_sim.load(MF / "schedule" / "ca7-jobflow.yaml")
    order = ca7_sim.order(net)
    assert order.index("LRRSORT") < order.index("LRRCALC") < order.index("LRRRECON")
    assert "LRRSORT --> LRRCALC" in ca7_sim.mermaid(net)


@pytest.mark.skipif(shutil.which("cobc") is None, reason="GnuCOBOL not installed")
def test_batch_end_to_end_reconciles(tmp_path, data_dir):
    root = Path(__file__).resolve().parents[1]
    subprocess.run(
        [
            sys.executable,
            "-m",
            "loan_risk.cli",
            "batch",
            "--database",
            f"sqlite:///{tmp_path / 'r.db'}",
        ],
        cwd=root,
        check=True,
    )
    (MF / "work").mkdir(exist_ok=True)
    subprocess.run(
        ["cobc", "-x", "-std=ibm", "-I", "copybooks", "-o", "work/lnrisk", "cobol/LNRISK.cbl"],
        cwd=MF,
        check=True,
    )
    rc = subprocess.run([sys.executable, "tools/ca7_sim.py", "schedule/ca7-jobflow.yaml"], cwd=MF)
    assert rc.returncode == 0
    log = json.loads((root / "out" / "mainframe" / "CA7.LOG.json").read_text())
    assert len(log) == 6
    assert all(job["state"] == "COMPLETE" for job in log.values())
