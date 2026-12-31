# Architecture

```mermaid
flowchart TB
  subgraph Sources
    V[Vendor SFTP<br/>XML feed]:::src
    C[Loan book CSV]:::src
    M[Mainframe FB-80<br/>loan master]:::src
  end
  subgraph Platform
    I[Ingest + validation<br/>one rule set, every format]
    E[Expected-loss engine<br/>PD x LGD x EAD]
    DB[(PostgreSQL / SQLite<br/>tables + reporting views)]
    API[FastAPI<br/>JWT + RBAC + SCIM]
    AI[AI analyst<br/>agent + guardrails]
  end
  subgraph Batch["Mainframe batch (LRRNIGHT)"]
    S[DFSORT] --> L[COBOL LNRISK] --> R[Reconcile]
  end
  subgraph Consumers
    D[React dashboard]
    O[Angular ops console]
    P[Prometheus / Grafana]
  end
  V --> I
  C --> I
  M --> I
  M --> S
  I --> E --> DB --> API
  DB --> R
  API --> AI
  API --> D
  API --> P
  DB --> O
  classDef src fill:#fff4db,stroke:#f2a600
```

## Design decisions

| Decision | Why |
|---|---|
| One validation path for every format | CSV, XML, JSON and FB-80 records all pass through `validate_row`, so a rule change applies everywhere and the batch and online numbers cannot drift. |
| Decimal arithmetic, half-up rounding | Matches COBOL `ROUNDED`, which is what lets the reconciliation prove a zero-cent difference. |
| Rejections are data, not errors | Every rejected record is stored with its reasons - audit evidence and a support tool. |
| SQLite by default, PostgreSQL by URL | Runs anywhere with no setup; CI proves the same code on a real PostgreSQL server. |
| AI is optional by construction | The agent and narrative fall back to deterministic rules, so nothing depends on a model being up. |
| Static site for the UI | Pages hosting is free, fast and has nothing to patch; the pipeline refreshes the data. |

## Security model

Tokens carry `iss`, `aud`, `sub`, `preferred_username` and `roles`, like an OIDC access token
from Microsoft Entra ID. Roles are ordered **viewer < analyst < admin**. Deprovisioning a user
through SCIM revokes access immediately, even for tokens that have not expired yet.

<!-- SPDX-License-Identifier: MIT -->
