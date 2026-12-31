# Monitoring and logs

## Signals

| Signal | Source | Where to look |
|---|---|---|
| Structured logs | JSON per request: `request_id`, `path`, `status`, `latency_ms` | stdout → any log platform |
| Metrics | `/metrics` (Prometheus) | Grafana dashboard *Loan Risk Reporter* |
| Synthetic probes | `lrr health` every 6 hours | Ops console, incidents |
| Batch | CA-7 log, RC per job | Dashboard → Mainframe batch |

## Log searches

`lrr logs` answers the questions a Splunk search would. Equivalent SPL:

```text
index=lrr msg=request | stats count p95(latency_ms) by path
index=lrr msg=request status>=500 | timechart span=5m count
index=lrr request_id=4f2a9c1b7d3e          ← one request end to end
```

```bash
lrr logs out/api.log --out out/logs_analysis.json
```

## Alerts (Prometheus)

| Alert | Condition | Priority |
|---|---|---|
| ApiDown | scrape failing for 1 min | P1 |
| HighErrorRate | > 1% 5xx over 5 min | P2 |
| SlowRequests | p95 > 500 ms for 10 min | P3 |
| BatchRejectsSpike | > 25 rejected records | P3 |

## SLOs and error budget

Availability objective **99.5%** of probes. The error budget is the 0.5% allowed to fail;
`lrr health` reports how much is left. When it is gone, releases pause and reliability work
comes first.

<!-- SPDX-License-Identifier: MIT -->
