# Risk model

Expected loss is the average credit loss the bank should expect over a year:

**Expected loss = PD × LGD × EAD**

| Input | Meaning | Source in this model |
|---|---|---|
| **PD** | Probability of default | Internal rating A-E |
| **LGD** | Share of exposure lost if the borrower defaults | Collateral type |
| **EAD** | Exposure when default happens | Balance + 75% of the undrawn limit (CCF) |

| Rating | PD | | Collateral | LGD |
|:-:|--:|---|---|--:|
| A | 0.50% | | Real estate | 25% |
| B | 1.50% | | Equipment | 40% |
| C | 4.00% | | Receivables | 45% |
| D | 10.00% | | Unsecured | 65% |
| E | 25.00% | | | |

## Validation rules

A record is rejected - with every reason listed - when:

- the loan or borrower ID is malformed, or the loan ID repeats an accepted one
- the borrower type, province, rating or collateral is not on the allowed list
- the balance is negative or not numeric, or the credit limit is not positive
- a date is not a real calendar date, or maturity is not after origination

The COBOL program applies the same checks, which the reconciliation step proves.

## Controls

| Control | Threshold | Where it shows |
|---|---|---|
| Single-borrower concentration | above 5% of total EAD | Dashboard, `/api/v1/exceptions`, report |
| Over-limit drawing | balance > approved limit | Dashboard, API, report |
| Rejected records | any | Dashboard, API, batch REJOUT |

!!! note "Illustrative parameters"
    The PD and LGD tables are illustrative round numbers, not calibrated estimates.

<!-- SPDX-License-Identifier: MIT -->
