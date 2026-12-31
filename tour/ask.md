<!-- SPDX-License-Identifier: MIT -->

<a href="https://jamierowe15.github.io/loan-risk-reporter/#ai-analyst"><img src="../assets/ui/hero-ask.svg" width="100%" alt="Open the AI analyst on the live dashboard"></a>

# Ask the AI analyst

Ask *"Are there any concentration breaches?"* and the analyst does not guess. It picks a tool, reads the real data, then writes its answer.

```mermaid
flowchart LR
  Q["Your question"] --> M["Model picks<br/>a tool"] --> D["Real figures"] --> W["Draft answer"] --> G{"Every number<br/>in the data?"}
  G -->|yes| A["You see it"]
  G -->|no| R["A plain answer<br/>from rules"]
  classDef q fill:#fac39b,stroke:#d57b46,color:#592709
  classDef m fill:#c0b8f4,stroke:#7066c6,color:#281e66
  classDef g fill:#9ddcbd,stroke:#3f9c74,color:#0b412b
  class Q q
  class M,D,W m
  class G,A,R g
```

**The guard at the door.** Before you see an answer, every dollar figure and every loan number in it is checked against the data. One made-up number and the whole answer is thrown away.

<details>
<summary><b>What if the AI service is down?</b></summary>
<br>

You still get an answer, written from rules. The platform never depends on a model being available. The trace under each answer says which one you got.

</details>

<p align="right"><a href="recover.md"><img src="../assets/ui/button-next.svg" height="48" alt="Next: Recover from failure"></a></p>

<p align="right"><a href="recover.md">Recover from failure</a></p>

## Open it

- [The guard](../src/loan_risk/ai/guardrails.py)
- [The analyst](../src/loan_risk/ai/agent.py)
- [The exam it takes on every push](../src/loan_risk/ai/evals.py)
- [How it fits together](https://jamierowe15.github.io/loan-risk-reporter/docs/ai/)

---

[Front page](../README.md) · [Back: Run it on the mainframe](batch.md)
