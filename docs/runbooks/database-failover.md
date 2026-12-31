# DB-01 · Database failover

**Objectives:** RTO 2 minutes, RPO 1 minute. Proven on every pipeline run by the
`failover` drill in `resilience/drills.py`.

1. **Confirm the primary is really down** - not a network blip:
   `pg_isready -h <primary>`; check from two places.
2. **Check replica lag** before promoting:
   `SELECT now() - pg_last_xact_replay_timestamp();`
3. **Fence the old primary** so it cannot come back as a second writer.
4. **Promote:** `pg_ctl -D <replica-data> promote` (or the cloud console's failover).
5. **Repoint the application** (`DATABASE_URL` / DNS) and restart pods:
   `kubectl -n loan-risk rollout restart deploy/lrr-api`.
6. **Validate:** `/ready` returns 200; `SELECT COUNT(*) FROM loans` matches the last run log.
7. **Rebuild a new replica** from the new primary - you have no redundancy until you do.

<!-- SPDX-License-Identifier: MIT -->
