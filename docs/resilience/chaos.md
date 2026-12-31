# Chaos testing

**Hypothesis:** killing API pods while traffic flows costs users less than 1% of requests.

| Step | How |
|---|---|
| Steady state | 2 ready replicas behind a Service, PDB `minAvailable: 1` |
| Load | A Job sends ~900 requests to `/ready` through the Service |
| Fault | Delete a pod, wait for the replacement to be ready, repeat |
| Measure | Failed requests / total requests |
| Pass | Availability ≥ 99% |

Why it holds: the **readiness probe** keeps new pods out of rotation until they can serve,
the **preStop** pause lets the Service drop a terminating pod before it stops listening, and
`maxUnavailable: 0` means rolling updates never reduce capacity.

Run it locally against any cluster:

```bash
kubectl apply -k k8s && k8s/chaos/run.sh out/chaos.json
```

<!-- SPDX-License-Identifier: MIT -->
