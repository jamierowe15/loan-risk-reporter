# Runbooks

| ID | Runbook | Trigger |
|---|---|---|
| BAT-01 | [Batch failure](batch-failure.md) | LRRNIGHT job RC > 4, late alert, reconciliation break |
| API-01 | [API outage](api-outage.md) | `ApiDown`, failed probes, incident opened by the health workflow |
| DB-01 | [Database failover](database-failover.md) | Primary unreachable |
| DB-02 | [Restore from backup](restore-from-backup.md) | Data loss or corruption |
| RSK-01 | [Concentration breach](concentration-breach.md) | Borrower above 5% of EAD |

Every runbook follows the same shape: **detect → triage → restore → validate → communicate**.

<!-- SPDX-License-Identifier: MIT -->
