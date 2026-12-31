<!-- SPDX-License-Identifier: MIT -->

<a href="https://jamierowe15.github.io/loan-risk-reporter/#resilience"><img src="../assets/ui/hero-recover.svg" width="100%" alt="Open the drill results on the live dashboard"></a>

# Recover from failure

A recovery plan nobody has tried is a guess. So every run breaks a real PostgreSQL database three ways and times the repair.

| Drill | What goes wrong | Must be back within | May lose at most |
|---|---|--:|--:|
| Restore a backup | The database is gone | 15 minutes | 1 hour of data |
| Turn back time | Someone deletes the wrong rows | 15 minutes | 5 minutes |
| Switch to the copy | The main server dies | 2 minutes | 1 minute |

After each one, the loans and their total are compared with what was there before.

Then Kubernetes gets its turn. Copies of the API are killed while about 900 calls flow through, and at least 99% of them must still succeed.

<details>
<summary><b>Which drill saves you from a mistake that was copied to the backup server too?</b></summary>
<br>

Turning back time. A copy follows every change, including the bad ones. Going back to the moment just before the mistake is the only one of the three that undoes it.

</details>

<p align="right"><a href="operate.md"><img src="../assets/ui/button-next.svg" height="48" alt="Next: Operate it"></a></p>

<p align="right"><a href="operate.md">Operate it</a></p>

## Open it

- [The drills](../resilience/drills.py)
- [The chaos test](../k8s/chaos/run.sh)
- [The recovery plan](https://jamierowe15.github.io/loan-risk-reporter/docs/resilience/dr-plan/)

---

[Front page](../README.md) · [Back: Ask the AI analyst](ask.md)
