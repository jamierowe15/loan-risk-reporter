# Disaster recovery plan

## Objectives

| Scenario | Strategy | RTO | RPO | Proven by |
|---|---|--:|--:|---|
| API pod or node failure | 2 replicas, PDB, readiness + preStop drain | 0 | n/a | Chaos test (99% availability under pod kills) |
| Database primary failure | Streaming replica promotion | 2 min | 1 min | `failover` drill |
| Bad change / accidental delete | Point-in-time recovery from WAL archive | 15 min | 5 min | `pitr` drill |
| Database lost | Restore logical backup | 15 min | 1 h | `backup-restore` drill |
| Region loss (Azure) | Geo-redundant SQL backups, ZRS storage, redeploy from Bicep | 4 h | 1 h | Bicep + runbook |
| Ransomware / compromise | Isolated clean-room restore from immutable backups | 24 h | last clean backup | Runbook DB-02 |

Measured results from the latest run are on the dashboard's **Resilience** tab.

## Single points of failure removed

| Component | SPOF | Mitigation |
|---|---|---|
| API | One instance | 2 replicas spread across nodes, `maxUnavailable: 0` rolling updates |
| Database | One server | Streaming replica + WAL archive + logical backups |
| Secrets | One copy | Key Vault with soft delete and purge protection |
| AI analyst | External model | Automatic rules-based fallback |
| Batch input | One delivery | Vendor keeps files until archived; checksum + quarantine |

## Cyber recovery

- **Immutable / isolated backups:** Key Vault purge protection, storage soft delete, and Azure
  SQL geo-backups are outside the reach of a compromised application identity.
- **Clean-room restore:** restore into an isolated resource group, scan, validate
  reconciliation, then cut over.
- **Recovery order:** identity → network → database → API → batch → dashboard
  (see the [BIA](bia.md)).

## Testing

| Test | Frequency |
|---|---|
| Backup restore, PITR, failover drills | Every pipeline run |
| Kubernetes chaos (pod kills under traffic) | Every pipeline run |
| Tabletop exercise (scenario walk-through) | Quarterly |
| Full DR failover to the secondary region | Annually |

<!-- SPDX-License-Identifier: MIT -->
