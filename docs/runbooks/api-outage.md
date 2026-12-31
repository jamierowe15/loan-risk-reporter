# API-01 · API outage

**Trigger:** `ApiDown` alert, failed synthetic probes, or an incident opened automatically.

## Triage (layer by layer)

```bash
lrr netcheck https://<api-host>/health      # DNS → TCP → TLS: which layer fails?
curl -s https://<api-host>/health           # process up?
curl -s https://<api-host>/ready            # database reachable and loaded?
kubectl -n loan-risk get pods,events        # crash loops, failed probes, evictions
kubectl -n loan-risk logs deploy/lrr-api --tail=100 | jq 'select(.level!="INFO")'
```

| Finding | Action |
|---|---|
| DNS or TCP fails | Network / ingress team; check recent network changes |
| `/health` ok, `/ready` 503 | Database - go to [DB-01](database-failover.md) |
| Pods crash-looping after a release | Roll back: `kubectl -n loan-risk rollout undo deploy/lrr-api` |
| Latency high, no errors | Capacity - see [capacity](../resilience/capacity.md) |

## Validate

Probes green, error rate < 1%, p95 < 500 ms, incident updated and closed.

<!-- SPDX-License-Identifier: MIT -->
