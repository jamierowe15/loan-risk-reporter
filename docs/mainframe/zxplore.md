# Run on z/OS (IBM Z Xplore)

The `Run on z/OS` workflow submits the real JCL to a z/OS system through **Zowe CLI** and
**z/OSMF** - the same path a developer uses from VS Code with Zowe Explorer.

1. In the repository, open **Settings → Secrets and variables → Actions** and add:
   `ZOS_HOST`, `ZOS_PORT` (z/OSMF port), `ZOS_USER`, `ZOS_PASSWORD`.
2. Open **Actions → Run on z/OS (IBM Z Xplore) → Run workflow**.

The workflow:

| Step | What it does |
|---|---|
| Allocate | Creates `&SYSUID..LRR.CBL`, `.COPYLIB`, `.LOAD` (PDSE) and the FB-80 loan master through z/OSMF |
| LRRALLOC | Defines the VSAM KSDS and the GDG base with IDCAMS |
| Upload | Source, copybook, and the loan master as an FB-80 sequential data set |
| LRRCOMP | Compiles and links LNRISK with Enterprise COBOL (`IGYWCL`) |
| LRRBATCH | Runs the nightly cycle; the job passes on `CC 0000` or `CC 0004` |
| Reconcile | Downloads SUMMARY and REJECTS from z/OS and reconciles them with the online engine to the cent |

Every job's full spool is printed in the run log and kept as the `zos-spool` artifact.

## From TSO/ISPF

```text
=3.4   DSNAME LEVEL: <userid>.LRR      browse the data sets
=3.4 → E on LRR.CBL(LNRISK)            edit the source
SUB  on LRRBATCH                       submit from the editor
=SD  → ST                              SDSF: check RC and browse RPTOUT
```

<!-- SPDX-License-Identifier: MIT -->
