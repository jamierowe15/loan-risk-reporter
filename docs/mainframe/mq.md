# MQ messaging

Batch and online systems often hand off through **IBM MQ**: the batch puts a message when
the network completes, and online consumers react without polling.

```mermaid
sequenceDiagram
  participant B as LRRNIGHT (batch)
  participant Q as MQ queue LRR.BATCH.EVENTS
  participant A as Risk API
  participant D as Dead-letter queue
  B->>Q: PUT {"network":"LRRNIGHT","rc":4,"loans":240}
  Q->>A: GET (triggered)
  A->>A: refresh report, update metrics
  Note over Q,D: after 3 backouts the message moves to the DLQ
```

| Concept | Use here |
|---|---|
| Queue manager / queue | `QM1` / `LRR.BATCH.EVENTS` |
| Persistence | Persistent messages - survive a queue-manager restart |
| Syncpoint | PUT inside the job's unit of work, committed only on RC <= 4 |
| Backout threshold | 3, then the dead-letter queue for investigation |
| Triggering | `TRIGGER TYPE(FIRST)` starts the consumer when a message arrives |

This is a design reference; the platform's own hand-off between batch and API is the
database and the `POST /api/v1/batch/run` endpoint.

<!-- SPDX-License-Identifier: MIT -->
