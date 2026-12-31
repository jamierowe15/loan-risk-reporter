# SPDX-License-Identifier: MIT
"""Database disaster-recovery drills with measured RTO and RPO.

Runs three real recovery exercises against throw-away PostgreSQL clusters:

  1. backup-restore   logical backup (pg_dump) -> database dropped -> pg_restore
  2. pitr             base backup + WAL archive -> accidental DELETE -> point-in-time recovery
  3. failover         streaming replica -> primary crashes -> replica promoted

Each drill records the measured recovery time (RTO) and data-loss window (RPO) and
compares them to the objectives in resilience/bia.yaml. Must run as a non-root user.

  python3 resilience/drills.py --out out/resilience_drills.json
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

import psycopg

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from loan_risk import db  # noqa: E402
from loan_risk.ingest import ingest, read_any  # noqa: E402

TARGETS = {  # seconds - see bia.yaml
    "backup-restore": {"rto": 900, "rpo": 3600},
    "pitr": {"rto": 900, "rpo": 300},
    "failover": {"rto": 120, "rpo": 60},
}


def pg_bin() -> Path:
    found = sorted(glob.glob("/usr/lib/postgresql/*/bin"), key=lambda p: int(p.split("/")[-2]))
    if not found:
        sys.exit("PostgreSQL server binaries not found")
    return Path(found[-1])


BIN = pg_bin()


def sh(*args: str, check: bool = True) -> str:
    cmd = [str(BIN / args[0]) if (BIN / args[0]).exists() else args[0], *args[1:]]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if check and proc.returncode:
        raise RuntimeError(f"{' '.join(cmd)} failed:\n{proc.stdout}\n{proc.stderr}")
    return proc.stdout


class Cluster:
    def __init__(self, base: Path, name: str, port: int):
        self.data = base / name
        self.port = port
        self.log = base / f"{name}.log"

    @property
    def url(self) -> str:
        return f"postgresql://{os.getenv('USER', 'postgres')}@127.0.0.1:{self.port}/postgres"

    def init(self, archive: Path | None = None) -> Cluster:
        sh("initdb", "-D", str(self.data), "-A", "trust", "--no-sync")
        conf = [
            f"port = {self.port}",
            "listen_addresses = '127.0.0.1'",
            "unix_socket_directories = ''",
            "wal_level = replica",
            "max_wal_senders = 5",
            "fsync = off",
        ]
        if archive:
            conf += ["archive_mode = on", f"archive_command = 'cp %p {archive}/%f'"]
        with (self.data / "postgresql.conf").open("a") as fh:
            fh.write("\n".join(conf) + "\n")
        with (self.data / "pg_hba.conf").open("a") as fh:
            fh.write("host replication all 127.0.0.1/32 trust\n")
        return self

    def start(self) -> None:
        sh("pg_ctl", "-D", str(self.data), "-l", str(self.log), "-w", "-t", "60", "start")

    def stop(self, mode: str = "fast") -> None:
        sh("pg_ctl", "-D", str(self.data), "-m", mode, "-w", "stop", check=False)

    def sql(self, statement: str, dbname: str = "postgres") -> list[tuple]:
        url = self.url.rsplit("/", 1)[0] + f"/{dbname}"
        with psycopg.connect(url, autocommit=True, connect_timeout=5) as conn, conn.cursor() as cur:
            cur.execute(statement)  # type: ignore[arg-type]
            return cur.fetchall() if cur.description else []

    def wait_ready(self, timeout: float = 60) -> float:
        start = time.perf_counter()
        while time.perf_counter() - start < timeout:
            try:
                self.sql("SELECT 1")
                return time.perf_counter() - start
            except psycopg.OperationalError:
                time.sleep(0.1)
        raise TimeoutError(f"cluster on {self.port} did not become ready")


def load_book(cluster: Cluster, dbname: str = "lrr") -> tuple[int, float]:
    cluster.sql(f"DROP DATABASE IF EXISTS {dbname}")
    cluster.sql(f"CREATE DATABASE {dbname}")
    engine = db.get_engine(
        cluster.url.replace("postgresql://", "postgresql+psycopg://").rsplit("/", 1)[0]
        + f"/{dbname}"
    )
    db.create_schema(engine)
    db.load(engine, ingest(read_any(ROOT / "data" / "loans.csv")), "loans.csv")
    engine.dispose()
    return fingerprint(cluster, dbname)


def fingerprint(cluster: Cluster, dbname: str = "lrr") -> tuple[int, float]:
    count, el = cluster.sql("SELECT COUNT(*), COALESCE(SUM(expected_loss),0) FROM loans", dbname)[0]
    return int(count), float(el)


def audit(cluster: Cluster, n: int, dbname: str = "lrr") -> None:
    cluster.sql(
        "CREATE TABLE IF NOT EXISTS audit_log (id serial PRIMARY KEY, at timestamptz DEFAULT now(), note text)",
        dbname,
    )
    for i in range(n):
        cluster.sql(f"INSERT INTO audit_log(note) VALUES ('txn {i}')", dbname)


def result(name: str, kind: str, rto: float, rpo: float, ok: bool, detail: str) -> dict:
    t = TARGETS[name]
    return {
        "name": name,
        "kind": kind,
        "rto_target_s": t["rto"],
        "rto_measured_s": round(rto, 2),
        "rpo_target_s": t["rpo"],
        "rpo_measured_s": round(rpo, 2),
        "passed": bool(ok and rto <= t["rto"] and rpo <= t["rpo"]),
        "detail": detail,
    }


@contextmanager
def workspace():
    base = Path(tempfile.mkdtemp(prefix="lrr-dr-"))
    try:
        yield base
    finally:
        shutil.rmtree(base, ignore_errors=True)


def drill_backup_restore(base: Path, port: int) -> dict:
    pg = Cluster(base, "br", port).init()
    pg.start()
    try:
        before = load_book(pg)
        dump = base / "lrr.dump"
        t_backup = time.time()
        sh("pg_dump", "-h", "127.0.0.1", "-p", str(port), "-Fc", "-f", str(dump), "lrr")
        time.sleep(1.0)
        audit(pg, 5)  # transactions after the backup - these are the RPO exposure
        t_incident = time.time()
        pg.sql("DROP DATABASE lrr WITH (FORCE)")  # the incident
        start = time.perf_counter()
        pg.sql("CREATE DATABASE lrr")
        sh("pg_restore", "-h", "127.0.0.1", "-p", str(port), "-d", "lrr", str(dump))
        after = fingerprint(pg)
        rto = time.perf_counter() - start
        ok = after == before
        return result(
            "backup-restore",
            "Logical backup",
            rto,
            t_incident - t_backup,
            ok,
            f"{after[0]} loans restored; EL ${after[1]:,.2f} matches pre-incident: {ok}",
        )
    finally:
        pg.stop()


def drill_pitr(base: Path, port: int) -> dict:
    archive = base / "wal_archive"
    archive.mkdir()
    pg = Cluster(base, "pitr", port).init(archive)
    pg.start()
    try:
        load_book(pg)
        sh(
            "pg_basebackup",
            "-h",
            "127.0.0.1",
            "-p",
            str(port),
            "-D",
            str(base / "basebackup"),
            "-X",
            "stream",
            "-c",
            "fast",
        )
        audit(pg, 3)
        good = fingerprint(pg)
        time.sleep(1.1)
        target = pg.sql("SELECT now()")[0][0]
        time.sleep(1.1)
        t_incident = time.time()
        pg.sql("DELETE FROM loans WHERE risk_rating IN ('A','B','C')", "lrr")  # the incident
        pg.sql("SELECT pg_switch_wal()")
        time.sleep(1.0)
        bad = fingerprint(pg)
    finally:
        pg.stop("immediate")

    start = time.perf_counter()
    restored = Cluster(base, "basebackup", port + 1)
    conf = restored.data / "postgresql.conf"
    text = (
        conf.read_text()
        .replace(f"port = {port}", f"port = {port + 1}")
        .replace("archive_mode = on", "archive_mode = off")
    )
    conf.write_text(
        text + f"\nrestore_command = 'cp {archive}/%f %p'\n"
        f"recovery_target_time = '{target.isoformat()}'\nrecovery_target_action = 'promote'\n"
    )
    (restored.data / "recovery.signal").touch()
    restored.start()
    try:
        restored.wait_ready()
        deadline = time.time() + 60
        while restored.sql("SELECT pg_is_in_recovery()")[0][0] and time.time() < deadline:
            time.sleep(0.2)
        after = fingerprint(restored)
        rto = time.perf_counter() - start
        ok = after == good and bad[0] < good[0]
        return result(
            "pitr",
            "Point-in-time recovery",
            rto,
            t_incident - target.timestamp(),
            ok,
            f"DELETE removed {good[0] - bad[0]} loans; recovered to {after[0]} loans "
            f"at {target.astimezone(UTC):%H:%M:%S} UTC",
        )
    finally:
        restored.stop()


def drill_failover(base: Path, port: int) -> dict:
    primary = Cluster(base, "primary", port).init()
    primary.start()
    replica = Cluster(base, "replica", port + 2)
    try:
        load_book(primary)
        sh(
            "pg_basebackup",
            "-h",
            "127.0.0.1",
            "-p",
            str(port),
            "-D",
            str(replica.data),
            "-X",
            "stream",
            "-R",
            "-c",
            "fast",
        )
        conf = replica.data / "postgresql.conf"
        conf.write_text(conf.read_text().replace(f"port = {port}", f"port = {port + 2}"))
        replica.start()
        replica.wait_ready()
        audit(primary, 20)
        committed = primary.sql("SELECT COUNT(*) FROM audit_log", "lrr")[0][0]
        deadline = time.time() + 30
        while time.time() < deadline:
            try:
                if replica.sql("SELECT COUNT(*) FROM audit_log", "lrr")[0][0] == committed:
                    break
            except psycopg.Error:
                pass
            time.sleep(0.1)
        lag = replica.sql(
            "SELECT COALESCE(EXTRACT(EPOCH FROM now() - pg_last_xact_replay_timestamp()),0)"
        )[0][0]
        primary.stop("immediate")  # the incident: primary crashes
        start = time.perf_counter()
        sh("pg_ctl", "-D", str(replica.data), "-w", "promote")
        while replica.sql("SELECT pg_is_in_recovery()")[0][0]:
            time.sleep(0.05)
        replica.sql("INSERT INTO audit_log(note) VALUES ('first write after failover')", "lrr")
        rto = time.perf_counter() - start
        survived = replica.sql("SELECT COUNT(*) FROM audit_log", "lrr")[0][0] - 1
        lost = committed - survived
        rpo = 0.0 if lost == 0 else float(lag)
        return result(
            "failover",
            "Streaming replica promotion",
            rto,
            rpo,
            lost == 0,
            f"replica promoted and accepting writes; {lost} committed transactions lost; "
            f"replay lag before crash {float(lag):.2f}s",
        )
    finally:
        replica.stop()
        primary.stop()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=ROOT / "out" / "resilience_drills.json")
    ap.add_argument("--port", type=int, default=55430)
    a = ap.parse_args()
    if os.geteuid() == 0:
        sys.exit("run drills as a non-root user (PostgreSQL refuses to start as root)")
    drills = []
    for i, fn in enumerate((drill_backup_restore, drill_pitr, drill_failover)):
        with workspace() as base:
            try:
                drills.append(fn(base, a.port + i * 10))
            except Exception as exc:  # a failed drill is a result, not a crash
                name = fn.__name__.removeprefix("drill_").replace("_", "-")
                drills.append(
                    result(name, "error", 9999, 9999, False, f"{type(exc).__name__}: {exc}"[:300])
                )
        d = drills[-1]
        print(
            f"{'PASS' if d['passed'] else 'FAIL'}  {d['name']:<15} RTO {d['rto_measured_s']:>7}s "
            f"(target {d['rto_target_s']}s)  RPO {d['rpo_measured_s']:>7}s (target {d['rpo_target_s']}s)  {d['detail']}"
        )
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(
        json.dumps(
            {
                "generated_at": datetime.now(UTC).isoformat(timespec="seconds"),
                "postgres": BIN.parent.name,
                "drills": drills,
            },
            indent=2,
        )
    )
    return 0 if all(d["passed"] for d in drills) else 1


if __name__ == "__main__":
    sys.exit(main())
