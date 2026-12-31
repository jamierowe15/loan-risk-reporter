<!-- SPDX-License-Identifier: MIT -->

<a href="https://github.com/jamierowe15/loan-risk-reporter/blob/main/src/loan_risk/risk.py"><img src="../assets/ui/hero-python.svg" width="100%" alt="Open the engine"></a>

# Python

The heart of the project: it reads the loans, checks them, does the sums and serves the results.

| Part | What it does |
|---|---|
| [Risk engine](../src/loan_risk/risk.py) | Chance of default × share lost × exposure |
| [Validation](../src/loan_risk/ingest.py) | One set of rules for CSV, XML, JSON and mainframe files |
| [API](../src/loan_risk/api.py) | Serves everything as JSON or XML |
| [Command line](../src/loan_risk/cli.py) | `lrr batch`, `lrr ask`, `lrr serve` |
| [File transfer](../src/loan_risk/integration/sftp.py) | Collects vendor files and sets damaged ones aside |

The code is type-checked and tested on Python 3.13 and 3.14.

<p align="right"><a href="web.md"><img src="../assets/ui/button-next.svg" height="48" alt="Next: React and Angular"></a></p>

<p align="right"><a href="web.md">React and Angular</a></p>

## Open it

- [The tests](https://github.com/jamierowe15/loan-risk-reporter/tree/main/tests)
- [Settings and packages](../pyproject.toml)
- [Get started](https://jamierowe15.github.io/loan-risk-reporter/docs/getting-started/)

---

[Front page](../README.md)
