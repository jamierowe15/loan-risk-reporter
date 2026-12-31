# Security policy

## Supported versions

| Version | Supported |
|---|:-:|
| 2.x | Yes |
| 1.x | No |

## Reporting a vulnerability

Please **do not open a public issue**. Use GitHub's private
[vulnerability reporting](https://github.com/jamierowe15/loan-risk-reporter/security/advisories/new)
instead. You will get an acknowledgement within 3 business days and a fix or mitigation plan
within 30 days for confirmed issues.

## Scope notes

- All data in this repository is synthetic.
- The development sign-in endpoint (`/auth/token`) is disabled when `AUTH_DEV_LOGIN=0`
  and production requires `JWT_SECRET`; the app refuses to start without it.

<!-- SPDX-License-Identifier: MIT -->
