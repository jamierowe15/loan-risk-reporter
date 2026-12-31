#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# Chaos test: kill API pods while traffic flows and measure what users would see.
# Pass criterion: availability >= 99% across the run (PDB + readiness + preStop drain).
set -euo pipefail
NS=loan-risk
OUT=${1:-out/chaos.json}
TARGET=0.99
KILLS=2

kubectl -n "$NS" delete job loadgen --ignore-not-found
kubectl apply -f k8s/chaos/loadgen.yaml
kubectl -n "$NS" wait --for=condition=Ready pod -l app=loadgen --timeout=90s
sleep 8

for i in $(seq 1 "$KILLS"); do
  victim=$(kubectl -n "$NS" get pods -l app=lrr-api -o jsonpath='{.items[0].metadata.name}')
  echo "::notice::chaos round $i - deleting pod $victim"
  kubectl -n "$NS" delete pod "$victim" --wait=false
  sleep 2
  kubectl -n "$NS" wait --for=jsonpath='{.status.readyReplicas}'=2 deploy/lrr-api --timeout=180s
  sleep 10
done

kubectl -n "$NS" wait --for=condition=complete job/loadgen --timeout=400s
kubectl -n "$NS" logs job/loadgen > out/chaos_raw.txt
python3 - "$OUT" "$TARGET" "$KILLS" <<'PY'
import json, sys
out, target, kills = sys.argv[1], float(sys.argv[2]), int(sys.argv[3])
line = next(l for l in open("out/chaos_raw.txt") if l.startswith("RESULT "))
r = json.loads(line[7:])
r["availability"] = round(1 - r["failures"] / r["requests"], 5)
r.update(pods_killed=kills, target=target, passed=r["availability"] >= target)
json.dump(r, open(out, "w"), indent=2)
print(f"chaos: {r['requests']} requests, {r['failures']} failed, availability {r['availability']:.3%}")
sys.exit(0 if r["passed"] else 1)
PY
