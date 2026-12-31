<!-- SPDX-License-Identifier: MIT -->

<a href="https://jamierowe15.github.io/loan-risk-reporter/console/"><img src="../assets/ui/hero-grafana.svg" width="100%" alt="Open the ops console"></a>

# Prometheus and Grafana

Prometheus collects the numbers. Grafana draws them. Alerts wake someone up.

```mermaid
flowchart LR
  A["API"] -->|numbers every few seconds| P["Prometheus"]
  P --> G["Grafana<br/>dashboard"]
  P --> R{"A rule broken?"}
  R -->|yes| I["Alert"]
  classDef a fill:#9cc9f5,stroke:#3f7dc2,color:#0c2f5c
  classDef p fill:#f8b0a0,stroke:#cd6650,color:#5b1c10
  classDef g fill:#fac39b,stroke:#d57b46,color:#592709
  class A a
  class P,R,I p
  class G g
```

| Alert | When it fires |
|---|---|
| `ApiDown` | No answer for 1 minute |
| `HighErrorRate` | More than 1% of calls fail over 5 minutes |
| `SlowRequests` | The slowest 5% take over half a second, for 10 minutes |
| `BatchRejectsSpike` | More than 25 records refused in a batch |

Start both on your own computer with `docker compose up -d --build`.

<p align="right"><a href="../README.md"><img src="../assets/ui/button-home.svg" height="48" alt="Back to the front page"></a></p>

## Open it

- [The alert rules](../observability/alerts.yml)
- [What gets collected](../observability/prometheus.yml)
- [The Grafana dashboard](../observability/grafana/dashboards/loan-risk.json)
- [Logs and targets](https://jamierowe15.github.io/loan-risk-reporter/docs/operations/monitoring/)

---

[Front page](../README.md) · [Back: Azure](azure.md)
