# Mainframe batch track

The same expected-loss calculation runs as a classic nightly batch: sort, validate and
calculate in COBOL, extract, count, back up - then **reconcile to the cent** with the online engine.

```mermaid
flowchart LR
  LRRSORT["LRRSORT<br/>DFSORT by key"] --> LRRCALC["LRRCALC<br/>COBOL LNRISK"]
  LRRSORT --> LRRCNT["LRRCNT<br/>ICETOOL OCCUR"]
  LRRCALC --> LRRHIRSK["LRRHIRSK<br/>DFSORT INCLUDE"]
  LRRCALC --> LRRRECON["LRRRECON<br/>reconcile"]
  LRRCNT --> LRRRECON
  LRRHIRSK --> LRRRPT["LRRRPT<br/>publish"]
  LRRRECON --> LRRRPT
```

## Members

| Member | Type | Purpose |
|---|---|---|
| `cobol/LNRISK.cbl` | COBOL | Edit checks, PD/LGD/EAD/EL, print report, rejects, summary; RC 0/4/16 |
| `copybooks/LOANREC.cpy` | Copybook | 80-byte record with 88-levels for valid values |
| `jcl/LRRALLOC.jcl` | JCL | VSAM KSDS (IDCAMS DEFINE ... REUSE) and GDG base; rerunnable |
| `jcl/LRRCOMP.jcl` | JCL | Compile and link with `IGYWCL` |
| `jcl/LRRBATCH.jcl` | JCL | Nightly cycle: DFSORT, KSDS load, LNRISK, ICETOOL, extract, GDG backup |
| `sortcards/*.txt` | DFSORT | `OPTION EQUALS`, `SORT FIELDS`, `INCLUDE COND`, `OCCUR` |
| `schedule/ca7-jobflow.yaml` | Scheduling | CA-7 style network: requirements, MAXCC 4, calendar, late alert |
| `db2/LOANRISK.ddl` | Db2 | Tablespace, table, check constraints, indexes, read-only grant |
| `ims/*.dbd`, `ims/LRRPSB.psb` | IMS | HIDAM database, primary index, read-only PSB |

## Record layout (LRECL 80, RECFM FB)

| Field | Pos | Len | PIC |
|---|--:|--:|---|
| Loan ID | 1 | 6 | `X(06)` |
| Borrower ID | 7 | 6 | `X(06)` |
| Borrower type | 13 | 13 | `X(13)` |
| Province | 26 | 2 | `X(02)` |
| Rating | 28 | 1 | `X(01)` |
| Collateral | 29 | 11 | `X(11)` |
| Balance | 40 | 12 | `9(10)V99` |
| Credit limit | 52 | 12 | `9(10)V99` |
| Origination date | 64 | 8 | `9(08)` |
| Maturity date | 72 | 8 | `9(08)` |
| Filler | 80 | 1 | `X(01)` |

A unit test parses the copybook and fails if it ever drifts from the Python layout.

## Return codes

| RC | Meaning | Scheduler action |
|--:|---|---|
| 0 | Clean run | Release successors |
| 4 | Completed, rejects written | Release successors (MAXCC 4), review REJOUT |
| 16 | File error | Hold successors, page on-call - see [batch failure runbook](../runbooks/batch-failure.md) |

## Off-host and on-host

In CI the COBOL compiles with GnuCOBOL and the sort cards run through a small DFSORT
interpreter (`tools/dfsort_sim.py`) - the **same cards and the same COBOL source** run on z/OS.
To run on a real z/OS system, see [Run on z/OS](zxplore.md).

<!-- SPDX-License-Identifier: MIT -->
