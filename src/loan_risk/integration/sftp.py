# SPDX-License-Identifier: MIT
"""Managed file transfer: vendor drops files on SFTP -> verified -> landing zone -> ingest.

The same control points as an enterprise MFT/NDM flow:
  1. only files with a matching SHA-256 sidecar are collected
  2. collected files are moved to /archive on the server (no double processing)
  3. files that fail the checksum go to a local quarantine for investigation
  4. every transfer is written to a manifest (audit evidence)
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path

import asyncssh

ACCEPTED = (".xml", ".csv", ".json", ".dat")


@dataclass
class Transfer:
    file: str
    bytes: int
    sha256: str
    status: str  # collected | quarantined | skipped
    detail: str = ""


class _Server(asyncssh.SSHServer):
    def begin_auth(self, username: str) -> bool:
        return True


async def start_server(
    root: Path, host_key: asyncssh.SSHKey, client_pub: asyncssh.SSHKey, port: int = 0
) -> asyncssh.SSHAcceptor:
    """Small chrooted SFTP server (used in CI and tests in place of the vendor's server)."""
    root.mkdir(parents=True, exist_ok=True)
    for sub in ("inbound", "archive"):
        (root / sub).mkdir(exist_ok=True)

    def sftp_factory(chan: asyncssh.SSHServerChannel) -> asyncssh.SFTPServer:
        return asyncssh.SFTPServer(chan, chroot=str(root).encode())

    return await asyncssh.listen(
        "127.0.0.1",
        port,
        server_host_keys=[host_key],
        authorized_client_keys=asyncssh.import_authorized_keys(
            client_pub.export_public_key().decode()
        ),
        server_factory=_Server,
        sftp_factory=sftp_factory,
    )


async def pull(
    host: str,
    port: int,
    username: str,
    client_key: asyncssh.SSHKey,
    landing: Path,
    quarantine: Path,
    known_hosts: asyncssh.SSHKey | None = None,
) -> list[Transfer]:
    landing.mkdir(parents=True, exist_ok=True)
    quarantine.mkdir(parents=True, exist_ok=True)
    results: list[Transfer] = []
    kh = None
    if known_hosts is not None:
        kh = asyncssh.import_known_hosts(
            f"[{host}]:{port} {known_hosts.export_public_key().decode().strip()}\n"
        )
    async with (
        asyncssh.connect(
            host, port, username=username, client_keys=[client_key], known_hosts=kh
        ) as conn,
        conn.start_sftp_client() as sftp,
    ):
        names = sorted(await sftp.listdir("/inbound"))
        for name in names:
            if not name.endswith(ACCEPTED):
                continue
            remote = f"/inbound/{name}"
            if f"{name}.sha256" not in names:
                results.append(Transfer(name, 0, "", "skipped", "no checksum sidecar yet"))
                continue
            async with sftp.open(f"{remote}.sha256") as fh:
                expected = (await fh.read()).split()[0].strip()
            local = landing / name
            await sftp.get(remote, local)
            digest = hashlib.sha256(local.read_bytes()).hexdigest()
            if digest != expected:
                local.replace(quarantine / name)
                results.append(
                    Transfer(
                        name,
                        local.stat().st_size if local.exists() else 0,
                        digest,
                        "quarantined",
                        "checksum mismatch",
                    )
                )
                continue
            await sftp.rename(remote, f"/archive/{name}")
            await sftp.rename(f"{remote}.sha256", f"/archive/{name}.sha256")
            results.append(Transfer(name, local.stat().st_size, digest, "collected"))
    manifest = landing / f"manifest-{datetime.now(UTC):%Y%m%dT%H%M%S%f}.json"
    manifest.write_text(json.dumps([asdict(r) for r in results], indent=2))
    return results
