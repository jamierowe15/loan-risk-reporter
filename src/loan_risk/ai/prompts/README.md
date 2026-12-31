# Prompt library

| File | Used by | Purpose |
|---|---|---|
| `narrative.system.md` | `ai/narrative.py` | Grounding rules for the committee summary |
| `narrative.user.md` | `ai/narrative.py` | Template; `{report_json}` is filled with the live report |
| `agent.system.md` | `ai/agent.py` | Behaviour of the tool-using operations agent |

Every change to a prompt is checked by `ai/evals.py` (run in CI): numbers in the output must
match the report, IDs must exist, and banned phrases are rejected.

