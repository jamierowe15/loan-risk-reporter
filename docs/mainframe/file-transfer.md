# File transfer

Vendors deliver files to an SFTP drop. `src/loan_risk/integration/sftp.py` collects them with
the controls an enterprise managed-file-transfer flow (TIBCO MFT, Connect:Direct/NDM) enforces:

| Control | Implementation |
|---|---|
| Completeness | Only files with a `.sha256` sidecar are collected; files still arriving are skipped |
| Integrity | SHA-256 recomputed after transfer; mismatches go to **quarantine** |
| No double processing | Collected files are moved to `/archive` on the server |
| Audit evidence | Every run writes a JSON manifest: file, size, hash, status |
| Host keys | The client pins the server host key |

```mermaid
flowchart LR
  V[Vendor] -->|feed.xml + feed.xml.sha256| S[(SFTP /inbound)]
  S --> C{checksum ok?}
  C -->|yes| L[Landing zone] --> I[Ingest + validation]
  C -->|no| Q[Quarantine]
  S -->|after collect| A[(SFTP /archive)]
```

On the mainframe side, the landing zone is the `&SYSUID..LRR.LOANS` data set that
`LRRBATCH` reads; on Azure it is the `landing` container in the data lake (see
[Azure landing zone](../cloud/azure.md)).

<!-- SPDX-License-Identifier: MIT -->
