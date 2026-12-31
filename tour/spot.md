<!-- SPDX-License-Identifier: MIT -->

<a href="https://jamierowe15.github.io/loan-risk-reporter/#controls"><img src="../assets/ui/hero-spot.svg" width="100%" alt="Open the controls on the live dashboard"></a>

# Spot the breach

Neither of B00999's loans is over its limit. Neither has the worst rating. Look at them one at a time and nothing is wrong.

Now add them together.

| | |
|---|--:|
| B00999, both loans | $13,860,000 |
| The whole loan book | $168,643,421 |
| Share held by one borrower | **8.2%** |
| Limit for one borrower | **5%** |

**That is the hidden problem.** If this one customer fails, more than 8% of the book is hit at once. It is called a concentration breach, and it only shows up when loans are grouped by borrower.

<details>
<summary><b>B00999 is not alone. How many borrowers break the limit?</b></summary>
<br>

Two. **B00081** holds 6.6% across three loans. The next largest, B00119, sits at 4.6%, just under the line.

</details>

Two other checks run alongside: loans drawn above their approved limit (9 found) and records that failed validation (7 held back).

<p align="right"><a href="batch.md"><img src="../assets/ui/button-next.svg" height="48" alt="Next: Run it on the mainframe"></a></p>

<p align="right"><a href="batch.md">Run it on the mainframe</a></p>

## Open it

- [What to do about a breach](https://jamierowe15.github.io/loan-risk-reporter/docs/runbooks/concentration-breach/)
- [The controls explained](https://jamierowe15.github.io/loan-risk-reporter/docs/operations/controls/)
- [The tests](../tests/test_risk.py)

---

[Front page](../README.md) · [Back: Score the loan](score.md)
