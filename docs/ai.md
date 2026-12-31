# AI analyst

Two features, one rule: **the model may only say what the data says.**

```mermaid
sequenceDiagram
  participant U as User
  participant A as Agent
  participant M as Model (GitHub Models)
  participant T as Tools
  participant G as Guardrails
  U->>A: "Any concentration breaches?"
  A->>M: question + tool definitions
  M->>A: call get_exceptions()
  A->>T: get_exceptions()
  T-->>A: breaches, over-limit, rejections
  A->>M: tool result
  M->>A: draft answer
  A->>G: check figures and IDs against tool results
  alt grounded
    G-->>U: answer + tool trace
  else not grounded / model unavailable
    G-->>U: rules-based answer + tool trace
  end
```

| Piece | File |
|---|---|
| OpenAI-compatible client, model discovery | `src/loan_risk/ai/client.py` |
| Prompt library | `src/loan_risk/ai/prompts/` |
| Agent with tool calling and trace | `src/loan_risk/ai/agent.py` |
| Guardrails | `src/loan_risk/ai/guardrails.py` |
| Evaluation suite | `src/loan_risk/ai/evals.py` |

## Guardrails

- every dollar figure must match a figure in the data (0.5% tolerance, 6% for "$2.7 million" style)
- every loan or borrower ID must exist
- banned phrases ("guarantee", "risk-free", buy/sell advice) are rejected
- answers are capped at 220 words

## In CI

The pipeline grants `models: read`, so the workflow token can call GitHub Models with no
stored API key. The evaluation suite checks tool selection and grounding for six questions
and publishes the results to the dashboard.

<!-- SPDX-License-Identifier: MIT -->
