# Running an incident bridge

## First 15 minutes

1. **Declare** - open the incident (P1/P2), start the bridge, name the incident manager.
2. **Assess impact** - who is affected, which service, since when. Check the dashboard and
   the ops console; confirm with the logs (`request_id`) and metrics.
3. **Assign** - one owner per workstream (application, database, infrastructure, vendor).
   Delegate; the incident manager coordinates, does not debug.
4. **Communicate** - first stakeholder update within 30 minutes.
5. **Restore first** - fail over, roll back or apply the runbook workaround; root cause later.

## Status update template

```text
[P1] Risk API degraded - update #2 - 14:35 ET
Impact:     Dashboard and API slow for all users since 14:02. No data loss.
Cause:      Database primary unresponsive; replica promotion in progress.
Actions:    14:20 failover started (runbook DB-01). 14:31 replica accepting writes.
Next:       Validate reconciliation, confirm latency back under 500 ms.
Next update 15:05 ET or sooner if status changes.
```

## Close-out

- Post-restoration validation: probes green, reconciliation 0 breaks, no new rejects
- Incident timeline in the record; problem record opened for P1/P2
- Post-incident review within 5 business days: what happened, what helped, what we change

<!-- SPDX-License-Identifier: MIT -->
