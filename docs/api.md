# REST API

Interactive reference: **[API reference](https://jamierowe15.github.io/loan-risk-reporter/api/)** (generated from the OpenAPI contract on every run).

| Method | Path | Role | Purpose |
|---|---|---|---|
| GET | `/health` | - | Liveness |
| GET | `/ready` | - | Readiness (database reachable and loaded) |
| GET | `/metrics` | - | Prometheus metrics |
| GET | `/api/v1/portfolio/summary` | viewer | Totals and EL rate |
| GET | `/api/v1/portfolio/report` | viewer | Full report |
| GET | `/api/v1/portfolio/by/{rating\|borrower_type\|province}` | viewer | Breakdowns |
| GET | `/api/v1/loans?rating=&band=&limit=` | analyst | Loan search |
| GET | `/api/v1/loans/{loan_id}` | analyst | One loan |
| GET | `/api/v1/exceptions` | analyst | Control exceptions |
| POST | `/api/v1/batch/run` | admin | Re-run the batch |
| GET | `/api/v1/ai/narrative` | viewer | Committee summary |
| POST | `/api/v1/ai/ask` | analyst | Ask the operations agent |
| POST | `/auth/token` | - | Development sign-in |
| GET/POST/PATCH | `/scim/v2/Users` | admin | SCIM 2.0 provisioning |

Every endpoint returns JSON; add `?format=xml` or `Accept: application/xml` for XML.
Every response carries an `x-request-id` header that also appears in the structured logs.

```bash
TOKEN=$(curl -s -X POST localhost:8000/auth/token -H 'content-type: application/json' \
  -d '{"username":"sam.analyst"}' | jq -r .access_token)
curl -s localhost:8000/api/v1/exceptions -H "Authorization: Bearer $TOKEN" | jq
```
