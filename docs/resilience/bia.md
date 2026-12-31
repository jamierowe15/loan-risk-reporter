# Business impact analysis

Recovery objectives per service, from `resilience/bia.yaml`:

| Service | Tier | RTO | RPO | Depends on |
|---|---|---|---|---|
| Loan risk database | Tier 1 - critical | 2 min (replica) / 15 min (restore) | 1 min / 5 min | Storage, network |
| Risk API | Tier 1 - critical | 0 (2 replicas) | n/a | Database, identity provider |
| Nightly batch (LRRNIGHT) | Tier 2 - important | 4 h (before 06:00) | previous night's file | File transfer, database |
| Managed file transfer | Tier 2 - important | 4 h | 0 | Network |
| Dashboard and reporting | Tier 3 - standard | 24 h | last pipeline run | Risk API |
| AI analyst | Tier 3 - standard | 0 (fallback) | n/a | Model endpoint (optional) |

```mermaid
flowchart BT
  NET[Network] --> STO[Storage]
  STO --> DB[(Loan risk database)]
  IDP[Identity provider] --> API[Risk API]
  DB --> API
  NET --> MFT[File transfer]
  MFT --> BATCH[Nightly batch]
  DB --> BATCH
  API --> DASH[Dashboard]
  API --> AI[AI analyst]
```

<!-- SPDX-License-Identifier: MIT -->
