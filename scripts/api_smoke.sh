#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# Start the API, drive synthetic traffic, analyse its logs, probe its health and
# export the OpenAPI contract. Produces out/logs_analysis.json, out/status.json, out/openapi.json.
set -euo pipefail
mkdir -p out
LLM_DISABLED=1 DATABASE_URL="${DATABASE_URL:-sqlite:///out/api.db}" \
  python -m uvicorn loan_risk.api:app --host 127.0.0.1 --port 8000 --no-access-log > out/api.log 2>&1 &
PID=$!
trap 'kill $PID 2>/dev/null || true' EXIT
for i in $(seq 1 60); do curl -fs http://127.0.0.1:8000/ready >/dev/null && break; sleep 0.5; done
python scripts/traffic.py http://127.0.0.1:8000 --requests 400
curl -fs http://127.0.0.1:8000/openapi.json -o out/openapi.json
lrr health --target "API liveness=http://127.0.0.1:8000/health" \
           --target "API readiness=http://127.0.0.1:8000/ready" \
           --target "Metrics endpoint=http://127.0.0.1:8000/metrics" \
           --target "OpenAPI contract=http://127.0.0.1:8000/openapi.json" \
           --history out/health_history.json --out out/status.json
kill $PID; wait $PID 2>/dev/null || true
lrr logs out/api.log --out out/logs_analysis.json
