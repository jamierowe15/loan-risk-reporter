# SPDX-License-Identifier: MIT
import hashlib

import asyncssh

from loan_risk.ingest import ingest, read_any
from loan_risk.integration import sftp


async def test_sftp_transfer_with_checksums(tmp_path, data_dir):
    host_key = asyncssh.generate_private_key("ssh-ed25519")
    client_key = asyncssh.generate_private_key("ssh-ed25519")
    root = tmp_path / "vendor"
    server = await sftp.start_server(root, host_key, client_key)
    port = server.sockets[0].getsockname()[1]
    try:
        good = (data_dir / "vendor_feed.xml").read_bytes()
        (root / "inbound" / "feed.xml").write_bytes(good)
        (root / "inbound" / "feed.xml.sha256").write_text(hashlib.sha256(good).hexdigest())
        (root / "inbound" / "tampered.xml").write_bytes(good + b"<!-- x -->")
        (root / "inbound" / "tampered.xml.sha256").write_text(hashlib.sha256(good).hexdigest())
        (root / "inbound" / "early.csv").write_text("loan_id\n")  # sidecar not delivered yet

        results = await sftp.pull(
            "127.0.0.1",
            port,
            "vendor",
            client_key,
            tmp_path / "landing",
            tmp_path / "quarantine",
            known_hosts=host_key,
        )
    finally:
        server.close()

    status = {r.file: r.status for r in results}
    assert status == {
        "early.csv": "skipped",
        "feed.xml": "collected",
        "tampered.xml": "quarantined",
    }
    assert (root / "archive" / "feed.xml").exists() and (
        tmp_path / "quarantine" / "tampered.xml"
    ).exists()
    assert len(ingest(read_any(tmp_path / "landing" / "feed.xml")).loans) == 40
    assert list((tmp_path / "landing").glob("manifest-*.json"))
