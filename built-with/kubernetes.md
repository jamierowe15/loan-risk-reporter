<!-- SPDX-License-Identifier: MIT -->

<a href="https://jamierowe15.github.io/loan-risk-reporter/#resilience"><img src="../assets/ui/hero-kubernetes.svg" width="100%" alt="Open the chaos test results"></a>

# Kubernetes

Two copies of the API run side by side. If one dies, the other carries on while a new one starts.

| Rule | Why |
|---|---|
| Never fewer than one copy, even in maintenance | Someone is always there to answer |
| A new copy gets no calls until it says it is ready | Nobody hits a half-started server |
| A stopping copy waits before it leaves | Calls already on the way still arrive |
| No administrator rights, read-only disk | A break-in has very little to work with |

Every run kills copies while about 900 calls flow through. At least 99% must succeed.

<p align="right"><a href="azure.md"><img src="../assets/ui/button-next.svg" height="48" alt="Next: Azure"></a></p>

<p align="right"><a href="azure.md">Azure</a></p>

## Open it

- [The deployment](../k8s/deployment.yaml)
- [Who may call it](../k8s/networkpolicy.yaml)
- [The chaos test](../k8s/chaos/run.sh)
- [More about it](https://jamierowe15.github.io/loan-risk-reporter/docs/cloud/kubernetes/)

---

[Front page](../README.md) · [Back: PostgreSQL](postgresql.md)
