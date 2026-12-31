<!-- SPDX-License-Identifier: MIT -->

<a href="https://jamierowe15.github.io/loan-risk-reporter/api/"><img src="../assets/ui/hero-secure.svg" width="100%" alt="Open the API reference"></a>

# Lock it down

Loan data is private, so every call has to say who is asking.

| Role | Can do |
|---|---|
| Viewer | Read the summary and the report |
| Analyst | Also look up single loans, see breaches and question the AI |
| Admin | Also run the batch again and manage people |

- People are added and removed through **SCIM**, the standard that company directories use.
- The container does not run as an administrator, and cannot write to its own disk.
- Every push is scanned for risky code, leaked secrets and unsafe packages.

<details>
<summary><b>Someone leaves the company. How do they lose access?</b></summary>
<br>

The company directory tells the platform through SCIM, and their account is switched off. Nobody has to remember to do it by hand.

</details>

<p align="right"><a href="prove.md"><img src="../assets/ui/button-next.svg" height="48" alt="Next: Prove it all"></a></p>

<p align="right"><a href="prove.md">Prove it all</a></p>

## Open it

- [Sign-in and roles](../src/loan_risk/security.py)
- [Security in the project](https://jamierowe15.github.io/loan-risk-reporter/docs/engineering/security/)
- [How to report a problem](../SECURITY.md)

---

[Front page](../README.md) · [Back: Operate it](operate.md)
