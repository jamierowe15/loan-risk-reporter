<!-- SPDX-License-Identifier: MIT -->

<a href="https://jamierowe15.github.io/loan-risk-reporter/#overview"><img src="../assets/ui/hero-score.svg" width="100%" alt="Open the live dashboard"></a>

# Score the loan

Meet borrower **B00999**. Two commercial loans, both under their limits, neither with the worst rating. Here is what the engine makes of them.

| | Loan L00008 | Loan L00009 |
|---|--:|--:|
| Secured by | Real estate | Equipment |
| Rating | C | D |
| Balance | $9,450,000 | $3,990,000 |
| Exposure if it defaults | $9,712,500 | $4,147,500 |
| Chance of default | 4% | 10% |
| Share lost if it does | 25% | 40% |
| **Expected loss** | **$97,125** | **$165,900** |

**Expected loss = chance of default × share lost × exposure.** Exposure counts the balance plus 75% of the credit not used yet, because borrowers in trouble tend to draw it down.

<details>
<summary><b>The smaller loan is expected to lose more. Why?</b></summary>
<br>

Equipment is worth less than a building when it has to be sold in a hurry, and a D rating means the borrower is two and a half times more likely to default. Size is not the same as risk.

</details>

240 loans go through this same calculation. Together they are expected to lose **$2,665,389**, or 1.58% of the money at risk.

<p align="right"><a href="spot.md"><img src="../assets/ui/button-next.svg" height="48" alt="Next: Spot the breach"></a></p>

<p align="right"><a href="spot.md">Spot the breach</a></p>

## Open it

- [The engine](../src/loan_risk/risk.py)
- [The full risk model](https://jamierowe15.github.io/loan-risk-reporter/docs/risk-model/)
- [Which records are refused, and why](../src/loan_risk/ingest.py)

---

[Front page](../README.md)
