# Azure landing zone

`infra/azure/main.bicep` describes the production-shaped deployment. It is compiled on every
CI run; `Azure deploy (what-if)` previews and optionally applies it using OpenID Connect,
so no cloud password is ever stored.

| Resource | Configuration |
|---|---|
| App Service (Linux container) | Managed identity, HTTPS only, TLS 1.2, health check on `/ready`, Key Vault references |
| Azure SQL Database | Entra ID-only authentication, serverless GP, geo-redundant backups, 14-day PITR |
| Storage (ADLS Gen2) | Hierarchical namespace, ZRS, no public access, soft delete; `landing`, `curated`, `quarantine` |
| Data Factory | Managed identity; pipeline `LandingToCurated` copies CSV → Parquet with retries |
| Key Vault | RBAC, soft delete, purge protection |
| Log Analytics + App Insights | App Service HTTP and console logs, all metrics |
| Role assignments | API → *Key Vault Secrets User*; Data Factory → *Storage Blob Data Contributor* |

```bash
az group create -n rg-lrr-dev -l canadacentral
az deployment group what-if -g rg-lrr-dev -f infra/azure/main.bicep -p infra/azure/main.parameters.json
```

<!-- SPDX-License-Identifier: MIT -->
