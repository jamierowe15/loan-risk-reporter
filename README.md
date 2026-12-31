<p align="center">
  <a href="https://jamierowe15.github.io/loan-risk-reporter/"><img src="assets/banner.svg" alt="Loan Risk Reporter. Credit risk, from loan book to board report." width="100%"></a>
</p>

<p align="center">
  <a href="https://jamierowe15.github.io/loan-risk-reporter/"><img alt="Open the live dashboard" src="assets/ui/button-dashboard.svg" height="52"></a>
  <a href="tour/score.md"><img alt="Follow the money" src="assets/ui/button-tour.svg" height="52"></a>
</p>

<p align="center">
  <a href="https://jamierowe15.github.io/loan-risk-reporter/docs/"><img alt="Read the docs" src="assets/ui/button-docs.svg" height="46"></a>
  <a href="https://jamierowe15.github.io/loan-risk-reporter/api/"><img alt="API reference" src="assets/ui/button-api.svg" height="46"></a>
  <a href="https://jamierowe15.github.io/loan-risk-reporter/console/"><img alt="Ops console" src="assets/ui/button-console.svg" height="46"></a>
</p>

<p align="center">
  <a href="built-with/python.md"><img alt="Python" src="assets/ui/pill-python.svg" height="34"></a>
  <a href="built-with/web.md"><img alt="React" src="assets/ui/pill-react.svg" height="34"></a>
  <a href="built-with/web.md"><img alt="Angular" src="assets/ui/pill-angular.svg" height="34"></a>
  <a href="tour/batch.md"><img alt="COBOL" src="assets/ui/pill-cobol.svg" height="34"></a>
  <a href="built-with/postgresql.md"><img alt="PostgreSQL" src="assets/ui/pill-postgresql.svg" height="34"></a>
  <a href="built-with/kubernetes.md"><img alt="Kubernetes" src="assets/ui/pill-kubernetes.svg" height="34"></a>
  <a href="built-with/azure.md"><img alt="Azure" src="assets/ui/pill-azure.svg" height="34"></a>
  <a href="built-with/grafana.md"><img alt="Grafana" src="assets/ui/pill-grafana.svg" height="34"></a>
  <a href="LICENSE"><img alt="MIT license" src="assets/ui/pill-license.svg" height="34"></a>
</p>

<p align="center">
  <a href="https://github.com/jamierowe15/loan-risk-reporter/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/jamierowe15/loan-risk-reporter/actions/workflows/ci.yml/badge.svg"></a>
  <a href="https://github.com/jamierowe15/loan-risk-reporter/actions/workflows/pipeline.yml"><img alt="Platform pipeline" src="https://github.com/jamierowe15/loan-risk-reporter/actions/workflows/pipeline.yml/badge.svg"></a>
  <a href="https://github.com/jamierowe15/loan-risk-reporter/actions/workflows/mainframe-batch.yml"><img alt="Mainframe nightly" src="https://github.com/jamierowe15/loan-risk-reporter/actions/workflows/mainframe-batch.yml/badge.svg"></a>
  <a href="https://github.com/jamierowe15/loan-risk-reporter/actions/workflows/codeql.yml"><img alt="CodeQL" src="https://github.com/jamierowe15/loan-risk-reporter/actions/workflows/codeql.yml/badge.svg"></a>
  <a href="https://github.com/jamierowe15/loan-risk-reporter/actions/workflows/health.yml"><img alt="State of health" src="https://github.com/jamierowe15/loan-risk-reporter/actions/workflows/health.yml/badge.svg"></a>
</p>

## <a href="tour/score.md"><img src="assets/ui/head-story.svg" width="38" align="center" alt=""></a> Can you spot the problem?

A bank has lent money through 240 loans. One borrower has two of them. Both are under their limits, and neither has the worst rating.

| Loan | Borrower | Rating | Balance | Limit |
|---|---|:-:|--:|--:|
| L00008 | B00999 | C | $9,450,000 | $9,800,000 |
| L00009 | B00999 | D | $3,990,000 | $4,200,000 |

**Something is wrong with this picture, and no single loan will show it to you.**

<p align="center">
  <a href="tour/score.md"><img alt="Follow the money" src="assets/ui/button-tour.svg" height="52"></a>
</p>

**Loan Risk Reporter** takes a loan book from raw files to a board-ready report. It checks and scores every loan, finds the breaches, does the sum again in COBOL to be sure, survives being broken on purpose, and lets you ask an AI analyst that may only quote real figures. All of it runs on GitHub, on every push.

<a href="https://jamierowe15.github.io/loan-risk-reporter/">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/screenshots/dashboard-overview-dark.png">
  <img src="assets/screenshots/dashboard-overview.png" alt="The live dashboard: expected loss by rating, the committee summary and the breakdown by segment">
</picture>
</a>

## <a href="tour/score.md"><img src="assets/ui/head-inside.svg" width="38" align="center" alt=""></a> Look inside

<table>
<tr>
<td width="25%" align="center" valign="top"><a href="tour/score.md"><img src="assets/ui/tile-score.svg" width="160" alt="Score"></a><br>What could each loan cost, and why is the smaller one worse?</td>
<td width="25%" align="center" valign="top"><a href="tour/spot.md"><img src="assets/ui/tile-spot.svg" width="160" alt="Spot"></a><br>Two loans that look fine, and the problem they hide together</td>
<td width="25%" align="center" valign="top"><a href="tour/batch.md"><img src="assets/ui/tile-batch.svg" width="160" alt="Mainframe"></a><br>The same sum in COBOL, matching to the cent</td>
<td width="25%" align="center" valign="top"><a href="tour/ask.md"><img src="assets/ui/tile-ask.svg" width="160" alt="Ask the AI"></a><br>Answers with real figures, or no answer at all</td>
</tr>
<tr>
<td width="25%" align="center" valign="top"><a href="tour/recover.md"><img src="assets/ui/tile-recover.svg" width="160" alt="Recover"></a><br>Break the database on purpose, then time the repair</td>
<td width="25%" align="center" valign="top"><a href="tour/operate.md"><img src="assets/ui/tile-operate.svg" width="160" alt="Operate"></a><br>It opens its own incidents, and closes them</td>
<td width="25%" align="center" valign="top"><a href="tour/secure.md"><img src="assets/ui/tile-secure.svg" width="160" alt="Secure"></a><br>Who may see what, and who may change it</td>
<td width="25%" align="center" valign="top"><a href="tour/prove.md"><img src="assets/ui/tile-prove.svg" width="160" alt="Prove"></a><br>76 claims, each tied to its evidence</td>
</tr>
</table>

## <a href="https://jamierowe15.github.io/loan-risk-reporter/"><img src="assets/ui/head-try.svg" width="38" align="center" alt=""></a> Try it

<p align="center">
  <a href="https://jamierowe15.github.io/loan-risk-reporter/"><img alt="See the live dashboard" src="assets/ui/try-dashboard.svg" width="49%"></a>
  <a href="https://jamierowe15.github.io/loan-risk-reporter/docs/sample-report/"><img alt="Read a board report" src="assets/ui/try-report.svg" width="49%"></a>
  <a href="https://jamierowe15.github.io/loan-risk-reporter/#ai-analyst"><img alt="Question the AI" src="assets/ui/try-ask.svg" width="49%"></a>
  <a href="https://jamierowe15.github.io/loan-risk-reporter/#mainframe-batch"><img alt="Watch the COBOL batch" src="assets/ui/try-batch.svg" width="49%"></a>
  <a href="https://jamierowe15.github.io/loan-risk-reporter/docs/getting-started/"><img alt="Run it yourself" src="assets/ui/try-run.svg" width="49%"></a>
  <a href="https://github.com/jamierowe15/loan-risk-reporter/actions/workflows/pipeline.yml"><img alt="See it run on GitHub" src="assets/ui/try-actions.svg" width="49%"></a>
</p>

<table>
<tr>
<td width="50%"><a href="https://jamierowe15.github.io/loan-risk-reporter/#controls"><img src="assets/screenshots/dashboard-controls.png" alt="Borrowers against the 5% limit"></a><br><b>Two borrowers over the line</b></td>
<td width="50%"><a href="https://jamierowe15.github.io/loan-risk-reporter/#mainframe-batch"><img src="assets/screenshots/dashboard-mainframe.png" alt="The nightly COBOL jobs"></a><br><b>The nightly COBOL jobs</b></td>
</tr>
<tr>
<td><a href="https://jamierowe15.github.io/loan-risk-reporter/#resilience"><img src="assets/screenshots/dashboard-resilience.png" alt="How long each recovery took"></a><br><b>How long each recovery took</b></td>
<td><a href="https://jamierowe15.github.io/loan-risk-reporter/console/"><img src="assets/screenshots/ops-console.png" alt="The operators' console"></a><br><b>The operators' console</b></td>
</tr>
</table>

## <a href="https://jamierowe15.github.io/loan-risk-reporter/docs/architecture/"><img src="assets/ui/head-fits.svg" width="38" align="center" alt=""></a> How it fits together

```mermaid
flowchart LR
  IN["Loan files<br/>CSV, XML, mainframe"] --> V["Check"] --> E["Score"] --> DB[("PostgreSQL")]
  IN --> C["COBOL batch"] --> R{"Same to<br/>the cent?"}
  DB --> R
  DB --> API["API"]
  API --> AI["AI analyst<br/>and its guard"]
  API --> UI["Dashboard<br/>and console"]
  API --> M["Prometheus<br/>and Grafana"]
  classDef a fill:#fac39b,stroke:#d57b46,color:#592709
  classDef b fill:#9cc9f5,stroke:#3f7dc2,color:#0c2f5c
  classDef c fill:#f5dd9c,stroke:#c99d3f,color:#533903
  classDef d fill:#9ddcbd,stroke:#3f9c74,color:#0b412b
  classDef e fill:#c0b8f4,stroke:#7066c6,color:#281e66
  class IN a
  class V,E,API b
  class C,R c
  class DB d
  class AI,UI,M e
```

## <a href="https://github.com/jamierowe15/loan-risk-reporter/actions"><img src="assets/ui/head-runs.svg" width="38" align="center" alt=""></a> What runs on every push

| Workflow | What it proves |
|---|---|
| **CI** | Lint, format, type checks and 60+ tests on Python 3.13 and 3.14, against a live PostgreSQL; React and Angular builds; Bicep, Kubernetes, Compose and Docker validation |
| **Platform pipeline** | Risk batch on PostgreSQL → AI narrative and evals → COBOL network and reconciliation → API traffic, logs and health → DR drills → Kubernetes chaos → Prometheus/Grafana stack → **publishes the site** |
| **Mainframe nightly** | The CA-7 network as dependent jobs on the 02:00 weekday calendar |
| **State of health** | Probes the live site every 6 hours and opens or closes incidents |
| **CodeQL · Security** | Code scanning, secret scanning, dependency audits |
| **Release** | On a version tag: gate, container image, SBOM, release notes |
| **Run on z/OS** · **Azure deploy** | Optional. They run on real z/OS or Azure once the secrets are added |

## <a href="https://jamierowe15.github.io/loan-risk-reporter/docs/capabilities/"><img src="assets/ui/head-numbers.svg" width="38" align="center" alt=""></a> The full feature list

[`capabilities.yaml`](capabilities.yaml) lists **76 capabilities**, each linked to the files that prove it. The build fails if one goes missing. See the [full list](https://jamierowe15.github.io/loan-risk-reporter/docs/capabilities/).

<details>
<summary><b>Open the details</b></summary>

<table>
<tr>
<td width="50%" valign="top">

#### 📈 Risk engine and API
- **Expected loss = PD × LGD × EAD**, with collateral-based LGD and a credit-conversion factor
- One validation path for CSV, XML, JSON and mainframe FB-80 records. Every rejected record is stored with its reasons
- **FastAPI** REST API: JSON or XML, JWT bearer tokens, **role-based access**, **SCIM 2.0** provisioning
- Concentration and over-limit **control exceptions** on the dashboard and through the API

</td>
<td width="50%" valign="top">

#### 🖥️ Mainframe batch track
- **COBOL** `LNRISK` with copybook, edit checks and RC 0/4/16
- **JCL**: compile/link, IF-THEN-ELSE steps, **VSAM KSDS**, **GDG** backups
- **DFSORT / ICETOOL** cards and a **CA-7 style** job network with held successors
- **Db2** DDL and **IMS** DBD/PSB, plus an optional run on real z/OS through **Zowe**
- The batch totals **reconcile to the cent** with the online engine

</td>
</tr>
<tr>
<td valign="top">

#### 🛡️ Resilience you can measure
- **Backup/restore**, **point-in-time recovery** and **replica failover** drills, each with measured **RTO/RPO**
- **Chaos test**: pods are killed under live traffic in Kubernetes, and availability must stay at 99% or higher
- Business impact analysis, DR plan, SLOs and error budgets

</td>
<td valign="top">

#### 🤖 AI analyst with guardrails
- **Tool-calling agent** with an audit trace, plus a committee narrative written through **GitHub Models**
- **Guardrails** reject any figure or ID the data doesn't support
- An **evaluation suite** runs in CI, and a rules-based fallback means the platform never depends on a model

</td>
</tr>
<tr>
<td valign="top">

#### 🔧 Operations (ITIL)
- Incident priority from the **impact × urgency** matrix, with **ServiceNow-shaped** records
- Issue forms for incidents, problems and changes, plus release gating
- A scheduled **state-of-health** check opens and closes incidents automatically
- Runbooks, incident bridge playbook, **Splunk-style log analysis**, **Prometheus alerts**, **Grafana**

</td>
<td valign="top">

#### ☁️ Cloud and delivery
- **Azure Bicep** landing zone: App Service, Azure SQL (Entra ID only), ADLS Gen2, Data Factory, Key Vault
- **Docker** (non-root, read-only filesystem) and **Kubernetes** (restricted PSA, PDB, probes)
- **SFTP** managed file transfer with checksums, quarantine and manifests
- CodeQL, gitleaks, Dependabot, **SBOM**, versioned releases to GHCR

</td>
</tr>
</table>

</details>

<details>
<summary><b>Run it on your computer</b></summary>

```bash
git clone https://github.com/jamierowe15/loan-risk-reporter && cd loan-risk-reporter
pip install -e ".[dev]"

lrr batch                                   # validate, score, load, report → out/
lrr ask "Are there any concentration breaches?"
lrr serve                                   # API → http://127.0.0.1:8000/docs
pytest                                      # full suite
docker compose up -d --build                # API + PostgreSQL + Prometheus + Grafana
```

</details>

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

<details>
<summary><b>Project structure</b></summary>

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
├── tour/                 follow one borrower through the platform
├── built-with/           a page for each technology
├── docs/                 MkDocs Material site · runbooks · DR plan
├── capabilities.yaml     76 capabilities, each linked to its evidence and checked by CI
└── .github/              workflows · issue forms · PR template · Dependabot
```

</details>

## <a href="https://jamierowe15.github.io/loan-risk-reporter/docs/risk-model/"><img src="assets/ui/head-limits.svg" width="38" align="center" alt=""></a> Limits

- All loans are invented. The risk percentages are round numbers for illustration, not a bank's own.
- The database, Kubernetes and monitoring start up for each run on GitHub and then go away. The dashboard shows what they produced.
- The Azure template is checked on every push but is not running in the cloud.

## <a href="https://jamierowe15.github.io/loan-risk-reporter/docs/"><img src="assets/ui/head-more.svg" width="38" align="center" alt=""></a> Read more

| | |
|---|---|
| [Architecture](https://jamierowe15.github.io/loan-risk-reporter/docs/architecture/) | Components, design decisions, security model |
| [Risk model](https://jamierowe15.github.io/loan-risk-reporter/docs/risk-model/) | PD, LGD, EAD tables, validation rules, controls |
| [Mainframe](https://jamierowe15.github.io/loan-risk-reporter/docs/mainframe/) | Members, record layout, return codes, running on z/OS |
| [Runbooks](https://jamierowe15.github.io/loan-risk-reporter/docs/runbooks/) | Batch failure, API outage, failover, restore, concentration breach |
| [DR plan](https://jamierowe15.github.io/loan-risk-reporter/docs/resilience/dr-plan/) | Objectives, SPOFs removed, cyber recovery, testing |
| [ITIL processes](https://jamierowe15.github.io/loan-risk-reporter/docs/operations/itil/) | Incident, problem, change and release management |

Ideas and fixes are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md), the [code of conduct](CODE_OF_CONDUCT.md) and [SECURITY.md](SECURITY.md).

[MIT](LICENSE) © 2026 Jamie Rowe

<!-- SPDX-License-Identifier: MIT -->
