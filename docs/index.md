---
hide: [navigation]
---

# Loan Risk Reporter

**Credit risk, from loan book to board report.** A complete, runnable platform that takes a
loan book through validation, expected-loss calculation, control monitoring and reporting -
and proves it can survive failure.

<div class="grid cards" markdown>

-   :material-chart-bar:{ .lg } **Live dashboard**

    ---
    Expected loss by rating, segment and province, control exceptions and the AI summary.

    [:octicons-arrow-right-24: Open the dashboard](../)

-   :material-api:{ .lg } **REST API**

    ---
    FastAPI with JSON and XML, role-based access, SCIM provisioning and Prometheus metrics.

    [:octicons-arrow-right-24: API reference](https://jamierowe15.github.io/loan-risk-reporter/api/)

-   :material-console:{ .lg } **COBOL batch track**

    ---
    COBOL, JCL, DFSORT and a CA-7-style network that reconciles to the cent with the online engine.

    [:octicons-arrow-right-24: Mainframe](mainframe/index.md)

-   :material-shield-sync:{ .lg } **Measured resilience**

    ---
    Backup, point-in-time recovery, failover and Kubernetes chaos drills on every run.

    [:octicons-arrow-right-24: DR plan](resilience/dr-plan.md)

-   :material-robot-outline:{ .lg } **AI analyst**

    ---
    Tool-calling agent and committee narrative, with guardrails and an evaluation suite in CI.

    [:octicons-arrow-right-24: How it works](ai.md)

-   :material-clipboard-check-outline:{ .lg } **ITIL operations**

    ---
    Incident, problem and change records, runbooks, SLOs and automatic incident creation.

    [:octicons-arrow-right-24: Operations](operations/itil.md)

</div>

## What happens on every push

```mermaid
flowchart LR
  A[Push to main] --> B[CI: lint, types, tests<br/>Python 3.13 + 3.14]
  A --> C[Risk batch on PostgreSQL]
  C --> D[AI narrative + evals]
  C --> E[COBOL network LRRNIGHT<br/>+ reconciliation]
  A --> F[API smoke, traffic, logs]
  A --> G[DR drills: backup, PITR, failover]
  A --> H[Kubernetes chaos test]
  A --> I[Prometheus + Grafana stack]
  D & E & F & G & H & I --> J[Build site]
  J --> K[GitHub Pages]
```

All data is synthetic and generated from a fixed seed, so every run is reproducible.
