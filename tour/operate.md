<!-- SPDX-License-Identifier: MIT -->

<a href="https://jamierowe15.github.io/loan-risk-reporter/console/"><img src="../assets/ui/hero-operate.svg" width="100%" alt="Open the live ops console"></a>

# Operate it

Every six hours the platform checks its own live site. If something is wrong it opens an incident by itself, adds a note while the problem lasts, and closes it when things recover.

| Alert | When it fires | Priority |
|---|---|:-:|
| The API is down | No answer for 1 minute | P1 |
| Too many errors | More than 1% of calls fail over 5 minutes | P2 |
| Slow | The slowest 5% take over half a second, for 10 minutes | P3 |
| Too many bad records | More than 25 refused in a batch | P3 |

Priority is not a feeling. It comes from a table: how many people are affected, and how soon it matters.

<details>
<summary><b>The error budget runs out. What happens next?</b></summary>
<br>

New releases stop, and the team works on reliability until it recovers. The target is 99.5%, so the budget is the 0.5% that is allowed to fail.

</details>

<p align="right"><a href="secure.md"><img src="../assets/ui/button-next.svg" height="48" alt="Next: Lock it down"></a></p>

<p align="right"><a href="secure.md">Lock it down</a></p>

## Open it

- [The alerts](../observability/alerts.yml)
- [The self-check](../.github/workflows/health.yml)
- [What to do when the API is down](https://jamierowe15.github.io/loan-risk-reporter/docs/runbooks/api-outage/)
- [How incidents are run](https://jamierowe15.github.io/loan-risk-reporter/docs/operations/itil/)

---

[Front page](../README.md) · [Back: Recover from failure](recover.md)
