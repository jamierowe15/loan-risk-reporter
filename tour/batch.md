<!-- SPDX-License-Identifier: MIT -->

<a href="https://jamierowe15.github.io/loan-risk-reporter/#mainframe-batch"><img src="../assets/ui/hero-batch.svg" width="100%" alt="Open the batch on the live dashboard"></a>

# Run it on the mainframe

Banks still run sums like this overnight in COBOL. So does this project: same loans, same rules, written a second time in a different language.

```mermaid
flowchart LR
  A["Sort by loan"] --> B["COBOL<br/>calculates"]
  B --> C["Pull out<br/>high risk"]
  A --> D["Count by<br/>rating"]
  B --> E{"Same answer<br/>as Python?"}
  D --> E
  C --> F["Publish"]
  E -->|yes| F
  classDef a fill:#f5dd9c,stroke:#c99d3f,color:#533903
  classDef b fill:#9cc9f5,stroke:#3f7dc2,color:#0c2f5c
  classDef c fill:#9ddcbd,stroke:#3f9c74,color:#0b412b
  class A,D,C a
  class B b
  class E,F c
```

```text
RECON   COBOL EL $2,665,388.77 vs ONLINE EL $2,665,388.77  REJECTS 7/7  BREAKS=0
```

Two programs, written separately, agree **to the cent**.

<details>
<summary><b>What happens on a night when they do not agree?</b></summary>
<br>

The reconciliation job fails and the publishing job behind it never starts. Yesterday's report stays up, and nobody makes a decision on numbers that do not match.

</details>

<p align="right"><a href="ask.md"><img src="../assets/ui/button-next.svg" height="48" alt="Next: Ask the AI analyst"></a></p>

<p align="right"><a href="ask.md">Ask the AI analyst</a></p>

## Open it

- [The COBOL program](../mainframe/cobol/LNRISK.cbl)
- [The job network](../mainframe/schedule/ca7-jobflow.yaml)
- [The check to the cent](../mainframe/tools/reconcile.py)
- [Run it on a real mainframe](https://jamierowe15.github.io/loan-risk-reporter/docs/mainframe/zxplore/)

---

[Front page](../README.md) · [Back: Spot the breach](spot.md)
