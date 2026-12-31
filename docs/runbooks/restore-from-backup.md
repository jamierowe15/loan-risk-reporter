# DB-02 · Restore from backup

Use when data is lost or corrupted - an accidental `DELETE`, a bad load, ransomware.

| Situation | Method | RPO |
|---|---|---|
| Bad change at a known time | **Point-in-time recovery** to just before it | seconds |
| Database lost | Restore the latest logical backup (`pg_restore`) | backup interval |
| Suspected compromise | Restore into a **clean, isolated** environment first | last clean backup |

## Point-in-time recovery

```bash
# 1. restore the latest base backup into a new data directory
# 2. configure recovery
cat >> postgresql.conf <<EOF2
restore_command = 'cp /wal_archive/%f %p'
recovery_target_time = '2026-12-18 14:01:59+00'
recovery_target_action = 'promote'
EOF2
touch recovery.signal
pg_ctl -D <new-data-dir> start
```

## Validate

Row counts and expected-loss totals match the last good run log; reconciliation 0 breaks.
The `pitr` drill proves this sequence on every pipeline run.

<!-- SPDX-License-Identifier: MIT -->
