<!-- SPDX-License-Identifier: MIT -->

<a href="https://jamierowe15.github.io/loan-risk-reporter/#resilience"><img src="../assets/ui/hero-postgresql.svg" width="100%" alt="Open the drill results"></a>

# PostgreSQL

PostgreSQL holds the loans, the results and the reason for every refused record. It also has the hardest job here: being broken on purpose.

```mermaid
flowchart LR
  L["Loans"] --> P[("Main database")]
  P --> C[("Live copy")]
  P --> W["Every change,<br/>kept in order"]
  P --> B["Backups"]
  classDef a fill:#9ddcbd,stroke:#3f9c74,color:#0b412b
  classDef b fill:#9cc9f5,stroke:#3f7dc2,color:#0c2f5c
  class P,C a
  class L,W,B b
```

- **The live copy** takes over when the main server dies.
- **The record of changes** lets you go back to any moment.
- **Backups** bring everything back when both are lost.

<p align="right"><a href="kubernetes.md"><img src="../assets/ui/button-next.svg" height="48" alt="Next: Kubernetes"></a></p>

<p align="right"><a href="kubernetes.md">Kubernetes</a></p>

## Open it

- [Tables and queries](../src/loan_risk/db.py)
- [Reporting views](../src/loan_risk/sql/views.sql)
- [The drills](../resilience/drills.py)

---

[Front page](../README.md) · [Back: React and Angular](web.md)
