<div align="center">

<img src="assets/banner.svg" alt="Loan Risk Reporter - credit risk, from loan book to board report" width="100%">

<br>

[![CI](https://github.com/jamierowe15/loan-risk-reporter/actions/workflows/ci.yml/badge.svg)](https://github.com/jamierowe15/loan-risk-reporter/actions/workflows/ci.yml)
[![Platform pipeline](https://github.com/jamierowe15/loan-risk-reporter/actions/workflows/pipeline.yml/badge.svg)](https://github.com/jamierowe15/loan-risk-reporter/actions/workflows/pipeline.yml)
[![Mainframe nightly](https://github.com/jamierowe15/loan-risk-reporter/actions/workflows/mainframe-batch.yml/badge.svg)](https://github.com/jamierowe15/loan-risk-reporter/actions/workflows/mainframe-batch.yml)
[![CodeQL](https://github.com/jamierowe15/loan-risk-reporter/actions/workflows/codeql.yml/badge.svg)](https://github.com/jamierowe15/loan-risk-reporter/actions/workflows/codeql.yml)
[![State of health](https://github.com/jamierowe15/loan-risk-reporter/actions/workflows/health.yml/badge.svg)](https://github.com/jamierowe15/loan-risk-reporter/actions/workflows/health.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-2370cd.svg)](LICENSE)

[![Python](https://img.shields.io/badge/Python-3.13%20%7C%203.14-3776AB?logo=python&logoColor=white)](src/loan_risk)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)](src/loan_risk/api.py)
[![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)](web/src)
[![Angular](https://img.shields.io/badge/Angular-22-DD0031?logo=angular&logoColor=white)](console/src/app)
[![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?logo=typescript&logoColor=white)](web/src/data.ts)
[![COBOL](https://img.shields.io/badge/COBOL-JCL%20%C2%B7%20DFSORT%20%C2%B7%20VSAM-0e3d7e)](mainframe)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)](src/loan_risk/db.py)
[![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)](Dockerfile)
[![Kubernetes](https://img.shields.io/badge/Kubernetes-326CE5?logo=kubernetes&logoColor=white)](k8s)
[![Azure](https://img.shields.io/badge/Azure-Bicep-0078D4)](infra/azure)
[![Prometheus](https://img.shields.io/badge/Prometheus-E6522C?logo=prometheus&logoColor=white)](observability/prometheus.yml)
[![Grafana](https://img.shields.io/badge/Grafana-F46800?logo=grafana&logoColor=white)](observability)
[![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-2088FF?logo=githubactions&logoColor=white)](.github/workflows)

### [📊 Live dashboard](https://jamierowe15.github.io/loan-risk-reporter/) · [📚 Documentation](https://jamierowe15.github.io/loan-risk-reporter/docs/) · [🔌 API reference](https://jamierowe15.github.io/loan-risk-reporter/api/) · [🖥️ Ops console](https://jamierowe15.github.io/loan-risk-reporter/console/)

</div>

---

**Loan Risk Reporter** takes a loan book from raw files to a board-ready risk report, and proves
every step. It validates and scores 240 loans, flags control breaches, runs the same calculation as a
**COBOL batch that reconciles to the cent**, survives **measured disaster-recovery drills and
Kubernetes chaos tests**, and lets an **AI analyst** answer questions using real figures only.

Everything runs on GitHub Actions. Nothing needs to be installed to see it work.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/screenshots/dashboard-overview-dark.png">
  <img src="assets/screenshots/dashboard-overview.png" alt="Dashboard overview: expected loss by rating, committee summary and segment breakdown">
</picture>

## ✨ Highlights

<table>
<tr>
<td width="50%" valign="top">

### 📈 Risk engine and API
- **Expected loss = PD × LGD × EAD**, with collateral-based LGD and a credit-conversion factor
- One validation path for CSV, XML, JSON and mainframe FB-80 records. Every rejected record is stored with its reasons
- **FastAPI** REST API: JSON or XML, JWT bearer tokens, **role-based access**, **SCIM 2.0** provisioning
- Concentration and over-limit **control exceptions** on the dashboard and through the API

</td>
<td width="50%" valign="top">

### 🖥️ Mainframe batch track
- **COBOL** `LNRISK` with copybook, edit checks and RC 0/4/16
- **JCL**: compile/link, IF-THEN-ELSE steps, **VSAM KSDS**, **GDG** backups
- **DFSORT / ICETOOL** cards and a **CA-7 style** job network with held successors
- **Db2** DDL and **IMS** DBD/PSB, plus an optional run on real z/OS through **Zowe**
- The batch totals **reconcile to the cent** with the online engine

</td>
</tr>
<tr>
<td valign="top">

### 🛡️ Resilience you can measure
- **Backup/restore**, **point-in-time recovery** and **replica failover** drills, each with measured **RTO/RPO**
- **Chaos test**: pods are killed under live traffic in Kubernetes, and availability must stay at 99% or higher
- Business impact analysis, DR plan, SLOs and error budgets

</td>
<td valign="top">

### 🤖 AI analyst with guardrails
- **Tool-calling agent** with an audit trace, plus a committee narrative written through **GitHub Models**
- **Guardrails** reject any figure or ID the data doesn't support
- An **evaluation suite** runs in CI, and a rules-based fallback means the platform never depends on a model

</td>
</tr>
<tr>
<td valign="top">

### 🔧 Operations (ITIL)
- Incident priority from the **impact × urgency** matrix, with **ServiceNow-shaped** records
- Issue forms for incidents, problems and changes, plus release gating
- A scheduled **state-of-health** check opens and closes incidents automatically
- Runbooks, incident bridge playbook, **Splunk-style log analysis**, **Prometheus alerts**, **Grafana**

</td>
<td valign="top">

### ☁️ Cloud and delivery
- **Azure Bicep** landing zone: App Service, Azure SQL (Entra ID only), ADLS Gen2, Data Factory, Key Vault
- **Docker** (non-root, read-only filesystem) and **Kubernetes** (restricted PSA, PDB, probes)
- **SFTP** managed file transfer with checksums, quarantine and manifests
- CodeQL, gitleaks, Dependabot, **SBOM**, versioned releases to GHCR

</td>
</tr>
</table>

## 🧭 Architecture

```mermaid
flowchart LR
  subgraph In["Sources"]
    CSV[Loan book CSV]
    XML[Vendor XML via SFTP]
    FB[Mainframe FB-80]
  end
  subgraph Core["Platform"]
    V[Validation<br/>one rule set] --> E[Expected-loss<br/>engine] --> DB[(PostgreSQL)]
    DB --> API[FastAPI<br/>JWT · RBAC · SCIM]
    API --> AI[AI analyst<br/>agent + guardrails]
  end
  subgraph MF["Mainframe batch · LRRNIGHT"]
    S[DFSORT] --> C[COBOL LNRISK] --> R{Reconcile<br/>to the cent}
  end
  CSV & XML & FB --> V
  FB --> S
  DB --> R
  API --> UI[React dashboard<br/>Angular console]
  API --> M[Prometheus<br/>Grafana]
```

## 🔁 What runs on every push

| Workflow | What it proves |
|---|---|
| **CI** | Lint, format, type checks and 60+ tests on Python 3.13 and 3.14, against a live PostgreSQL; React and Angular builds; Bicep, Kubernetes, Compose and Docker validation |
| **Platform pipeline** | Risk batch on PostgreSQL → AI narrative and evals → COBOL network and reconciliation → API traffic, logs and health → DR drills → Kubernetes chaos → Prometheus/Grafana stack → **publishes the site** |
| **Mainframe nightly** | The CA-7 network as dependent jobs on the 02:00 weekday calendar |
| **State of health** | Probes the live site every 6 hours and opens or closes incidents |
| **CodeQL · Security** | Code scanning, secret scanning, dependency audits |
| **Release** | On a version tag: gate, container image, SBOM, release notes |
| **Run on z/OS** · **Azure deploy** | Optional. They run on real z/OS or Azure once the secrets are added |

<details>
<summary><b>📸 More screenshots</b></summary>

| Controls | Mainframe batch |
|---|---|
| ![Concentration chart with 5% limit and control exceptions](assets/screenshots/dashboard-controls.png) | ![CA-7 job flow and COBOL reconciliation](assets/screenshots/dashboard-mainframe.png) |
| **Resilience** | **Ops console (Angular)** |
| ![Measured RTO and RPO for each recovery drill](assets/screenshots/dashboard-resilience.png) | ![Operator console with probes, batch and DR](assets/screenshots/ops-console.png) |

</details>

## 🚀 Quick start

```bash
git clone https://github.com/jamierowe15/loan-risk-reporter && cd loan-risk-reporter
pip install -e ".[dev]"

lrr batch                                   # validate, score, load, report → out/
lrr ask "Are there any concentration breaches?"
lrr serve                                   # API → http://127.0.0.1:8000/docs
pytest                                      # full suite
docker compose up -d --build                # API + PostgreSQL + Prometheus + Grafana
```

<details>
<summary><b>Run the COBOL batch</b></summary>

```bash
sudo apt-get install gnucobol
lrr batch
cd mainframe && mkdir -p work
cobc -x -std=ibm -I copybooks -o work/lnrisk cobol/LNRISK.cbl
python3 tools/ca7_sim.py schedule/ca7-jobflow.yaml
```

```text
CA7-I200 LRRSORT  COMPLETE RC=0000  Sort loan master by key (DFSORT, OPTION EQUALS)
CA7-I200 LRRCALC  COMPLETE RC=0004  Validate and calculate expected loss (COBOL LNRISK)
CA7-I200 LRRCNT   COMPLETE RC=0000  Control totals by rating (ICETOOL OCCUR)
CA7-I200 LRRHIRSK COMPLETE RC=0000  High-risk watch-list extract (DFSORT INCLUDE)
CA7-I200 LRRRECON COMPLETE RC=0000  Reconcile COBOL totals with the online engine to the cent
           | RECON   COBOL EL $2,665,388.77 vs ONLINE EL $2,665,388.77  REJECTS 7/7  BREAKS=0
CA7-I999 NETWORK LRRNIGHT ENDED - ALL JOBS COMPLETE
```

</details>

## 🗂️ Project structure

```text
loan-risk-reporter/
├── src/loan_risk/        risk engine · database · API · security · telemetry · CLI
│   ├── ai/               LLM client · agent · guardrails · evals · prompt library
│   ├── ops/              ITIL records · health & SLOs · log analysis · network checks
│   └── integration/      SFTP managed file transfer
├── mainframe/            COBOL · copybook · JCL · sort cards · CA-7 network · Db2 · IMS
├── web/                  React + TypeScript dashboard
├── console/              Angular ops console
├── resilience/           DR drills · business impact analysis
├── k8s/                  manifests · chaos test
├── infra/azure/          Bicep landing zone
├── observability/        Prometheus · alert rules · Grafana dashboard
├── docs/                 MkDocs Material site · runbooks · DR plan
├── capabilities.yaml     76 capabilities, each linked to its evidence and checked by CI
└── .github/              workflows · issue forms · PR template · Dependabot
```

## 📋 Capability matrix

[`capabilities.yaml`](capabilities.yaml) lists **76 capabilities** across nine areas: software
engineering, AI, data and SQL, mainframe, operations, integration and identity, resilience, cloud,
and risk and controls. Each one points to the files that prove it, and CI fails if any of those
files go missing. See the [full matrix](https://jamierowe15.github.io/loan-risk-reporter/docs/capabilities/)
or the dashboard's *Capabilities* tab.

## 📚 Documentation

| | |
|---|---|
| [Architecture](https://jamierowe15.github.io/loan-risk-reporter/docs/architecture/) | Components, design decisions, security model |
| [Risk model](https://jamierowe15.github.io/loan-risk-reporter/docs/risk-model/) | PD, LGD, EAD tables, validation rules, controls |
| [Mainframe](https://jamierowe15.github.io/loan-risk-reporter/docs/mainframe/) | Members, record layout, return codes, running on z/OS |
| [Runbooks](https://jamierowe15.github.io/loan-risk-reporter/docs/runbooks/) | Batch failure, API outage, failover, restore, concentration breach |
| [DR plan](https://jamierowe15.github.io/loan-risk-reporter/docs/resilience/dr-plan/) | Objectives, SPOFs removed, cyber recovery, testing |
| [ITIL processes](https://jamierowe15.github.io/loan-risk-reporter/docs/operations/itil/) | Incident, problem, change and release management |

## 🤝 Contributing

Issues and pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) and the
[code of conduct](CODE_OF_CONDUCT.md). To report a vulnerability, see [SECURITY.md](SECURITY.md).

## 📄 License

[MIT](LICENSE) © 2026 Jamie Rowe. All data in this repository is synthetic.
