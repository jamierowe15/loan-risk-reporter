# Capacity and performance

| Measure | Objective | Source |
|---|---|---|
| p95 API latency | < 500 ms | `lrr_http_request_seconds`, `lrr logs` |
| Error rate | < 1% | `lrr_http_requests_total` |
| Pod CPU | request 100m, limit 500m | `k8s/deployment.yaml` |
| Pod memory | request 160 Mi, limit 384 Mi | `k8s/deployment.yaml` |
| Batch window | LRRNIGHT ends before 03:30 | CA-7 late alert |

## Forecasting

Track the loan count and p95 latency each run. If p95 grows faster than the loan count,
look at the query plan before adding replicas; if both grow together, scale out
(replicas are stateless) and size the database tier up. Review monthly.

<!-- SPDX-License-Identifier: MIT -->
