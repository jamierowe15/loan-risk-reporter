# RSK-01 · Concentration breach

**Trigger:** a borrower's exposure exceeds **5% of total EAD** (dashboard *Controls* tab,
`/api/v1/exceptions`, risk report).

1. **Confirm** the figures with the analyst endpoint and the borrower's loans:
   `GET /api/v1/loans?limit=500` filtered to the borrower.
2. **Check for data errors** first - duplicated loans, wrong borrower ID mapping.
3. **Escalate** to credit risk management with borrower, share, EAD and trend.
4. **Record** the decision: approved exception (with expiry), reduce exposure, or add collateral.
5. **Track** until the share is back under the limit or the exception is formally approved.

<!-- SPDX-License-Identifier: MIT -->
