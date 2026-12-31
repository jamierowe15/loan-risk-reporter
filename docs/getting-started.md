# Getting started

Everything runs in GitHub Actions - you do not need anything installed to see it work.
To run it yourself:

=== "Python only"

    ```bash
    pip install -e ".[dev]"
    lrr batch                 # validate, load, report -> out/
    lrr narrative             # AI committee summary (rules-based without a token)
    lrr ask "Any concentration breaches?"
    lrr serve                 # API on http://127.0.0.1:8000/docs
    pytest                    # full test suite
    ```

=== "Docker Compose"

    ```bash
    docker compose up -d --build
    # API         http://localhost:8000/docs
    # Prometheus  http://localhost:9090
    # Grafana     http://localhost:3000
    ```

=== "Mainframe track"

    ```bash
    sudo apt-get install gnucobol
    lrr batch
    cd mainframe && mkdir -p work
    cobc -x -std=ibm -I copybooks -o work/lnrisk cobol/LNRISK.cbl
    python3 tools/ca7_sim.py schedule/ca7-jobflow.yaml
    ```

=== "Dashboard"

    ```bash
    lrr batch && mkdir -p web/public/data && cp out/*.json web/public/data/
    cd web && npm ci && npm run dev
    ```

## Repository layout

| Path | What lives there |
|---|---|
| `src/loan_risk/` | Risk engine, database, API, AI analyst, ops toolkit, integrations |
| `mainframe/` | COBOL, copybook, JCL, sort cards, CA-7 network, Db2 and IMS definitions |
| `web/` | React + TypeScript dashboard |
| `console/` | Angular ops console |
| `resilience/` | DR drills and business impact analysis |
| `k8s/` | Kubernetes manifests and the chaos test |
| `infra/azure/` | Bicep landing zone |
| `observability/` | Prometheus, alert rules, Grafana dashboard |
| `docs/` | This site |

<!-- SPDX-License-Identifier: MIT -->
