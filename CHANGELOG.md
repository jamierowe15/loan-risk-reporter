# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [2.0.0] - 2026-12-18

### Added
- REST API (FastAPI) with JSON/XML output, JWT bearer tokens, role-based access and SCIM 2.0 provisioning
- AI analyst: guardrailed committee narrative, tool-calling operations agent and an evaluation suite (GitHub Models)
- Mainframe batch track: COBOL `LNRISK`, copybook, JCL, DFSORT/ICETOOL cards, CA-7 style network, Db2 and IMS definitions
- Reconciliation proving the COBOL batch and the online engine agree to the cent
- Resilience: backup/restore, point-in-time recovery and replica failover drills with measured RTO/RPO; Kubernetes chaos test
- React dashboard, Angular ops console and MkDocs documentation published to GitHub Pages
- Observability: structured JSON logs, Prometheus metrics and alerts, Grafana dashboard, log analysis
- ITIL toolkit: incident priority matrix, ServiceNow-shaped records, change gating, issue forms, runbooks
- SFTP managed file transfer with checksum verification, quarantine and manifests
- Azure landing zone in Bicep (App Service, Azure SQL, ADLS Gen2, Data Factory, Key Vault)
- CI/CD: lint, types, tests on Python 3.13 and 3.14, CodeQL, gitleaks, Dependabot, SBOM, release gating

### Changed
- Expected-loss model now includes EAD with a credit-conversion factor and collateral-based LGD
- Loan book expanded to 240 synthetic loans across ten provinces, plus deliberately invalid records

## [1.0.0] - 2026-10-07

### Added
- First version: CSV loan book, PD × LGD × EAD calculation, SQLite load with rejected-record log,
  SQL summaries, JSON report and unit tests

<!-- SPDX-License-Identifier: MIT -->
