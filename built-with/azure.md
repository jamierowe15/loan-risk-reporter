<!-- SPDX-License-Identifier: MIT -->

<a href="../infra/azure/main.bicep"><img src="../assets/ui/hero-azure.svg" width="100%" alt="Open the template"></a>

# Azure

One file describes a whole cloud home for the platform. It is compiled on every push, so it cannot quietly stop working.

| Piece | What it does |
|---|---|
| App Service | Runs the API |
| Azure SQL | Stores the data. Sign-in with company accounts only, no database passwords |
| Data Lake | Keeps incoming files: landing, curated and set aside |
| Data Factory | Moves and converts them |
| Key Vault | Holds the secrets |

Putting it in the cloud is optional. It is **not running on Azure today**, because that costs money.

<p align="right"><a href="grafana.md"><img src="../assets/ui/button-next.svg" height="48" alt="Next: Prometheus and Grafana"></a></p>

<p align="right"><a href="grafana.md">Prometheus and Grafana</a></p>

## Open it

- [The template](../infra/azure/main.bicep)
- [How to deploy it](https://jamierowe15.github.io/loan-risk-reporter/docs/cloud/azure/)
- [The deploy workflow](../.github/workflows/azure-deploy.yml)

---

[Front page](../README.md) · [Back: Kubernetes](kubernetes.md)
