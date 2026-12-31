# Kubernetes

| Manifest | Highlights |
|---|---|
| `namespace.yaml` | Pod Security Standard **restricted** enforced |
| `deployment.yaml` | 2 replicas, `maxUnavailable: 0`, startup/readiness/liveness probes, preStop drain, non-root, read-only root filesystem, all capabilities dropped, topology spread |
| `service.yaml` | ClusterIP on port 80 |
| `pdb.yaml` | `minAvailable: 1` - voluntary disruptions never take both pods |
| `networkpolicy.yaml` | Only same-namespace pods and the ingress controller reach the API |
| `kustomization.yaml` | `kubectl apply -k k8s` |

The pipeline creates a kind cluster, loads the image, deploys these manifests and runs the
[chaos test](../resilience/chaos.md).

<!-- SPDX-License-Identifier: MIT -->
