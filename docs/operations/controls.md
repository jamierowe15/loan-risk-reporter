# Controls and technology risk

## Control inventory

| ID | Control | Type | Frequency | Evidence |
|---|---|---|---|---|
| C-01 | Input validation rejects malformed records with reasons | Preventive, automated | Every load | `rejections` table, REJOUT |
| C-02 | Batch totals reconcile to the online engine (0 cent tolerance) | Detective, automated | Nightly | `RECON.json` |
| C-03 | Single-borrower concentration > 5% flagged | Detective, automated | Every load | `/api/v1/exceptions` |
| C-04 | Over-limit drawings flagged | Detective, automated | Every load | `/api/v1/exceptions` |
| C-05 | File transfers verified by SHA-256 and archived | Preventive, automated | Every transfer | Transfer manifest |
| C-06 | Role-based access; SCIM deprovisioning revokes access | Preventive, automated | Continuous | API tests |
| C-07 | Changes pass the release gate | Preventive, automated | Every release | Release workflow |
| C-08 | Recovery drills meet RTO / RPO | Detective, automated | Every pipeline run | `resilience.json` |
| C-09 | AI output checked against source data | Preventive, automated | Every answer | Guardrail verdicts |

## Testing a control

Each control is tested for **design effectiveness** (would it catch the risk if it runs?)
and **operating effectiveness** (did it run, every time, as designed?).

| Control | Design test | Operating test |
|---|---|---|
| C-01 | Seven deliberately bad records - each must be rejected with the right reason (`tests/test_ingest.py`) | Every pipeline run: rejected count = 7, stored with reasons |
| C-02 | Change one cent in the COBOL input - reconciliation must fail with RC 12 | Nightly network: `breaks = 0` |
| C-05 | Tampered file must be quarantined (`tests/test_sftp.py`) | Manifest exists for every run |
| C-06 | Viewer gets 403 on analyst endpoints; deprovisioned user gets 401 (`tests/test_api.py`) | Tests run on every change |

Exceptions found by testing are raised as issues, tracked to closure, and retested.

<!-- SPDX-License-Identifier: MIT -->
