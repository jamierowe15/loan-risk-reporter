# ITIL processes

## Incident management

Priority comes from the ITIL **impact × urgency** matrix (`src/loan_risk/ops/itsm.py`):

| Impact \ Urgency | 1 High | 2 Medium | 3 Low |
|---|:-:|:-:|:-:|
| **1 Extensive** | P1 Critical | P2 High | P3 Moderate |
| **2 Significant** | P2 High | P3 Moderate | P4 Low |
| **3 Minor** | P3 Moderate | P4 Low | P5 Planning |

| Priority | First response | Bridge? | Updates to stakeholders |
|---|---|---|---|
| P1 | 15 min | Yes, immediately | Every 30 min |
| P2 | 30 min | If not restored in 1 h | Every hour |
| P3 | 4 h | No | On resolution |

Incidents are raised by people (the **Incident** issue form) or automatically - the
[state-of-health workflow](monitoring.md) opens one when a probe fails, comments while it
keeps failing and closes it when probes recover. Records serialise to ServiceNow's
`incident` table fields, so the same payload could be POSTed to `/api/now/table/incident`.

## Problem management

Recurring or major incidents get a **Problem record**: linked incidents, five whys, known
error / workaround and the permanent fix with its change. See the issue form.

## Change enablement

| Type | Approval | Example |
|---|---|---|
| Standard | Pre-approved | Dependency patch via Dependabot with green CI |
| Normal | Code-owner review | New feature, schema change |
| Emergency | Retrospective review | Fix for a P1 |

A change cannot be scheduled unless it has an implementation plan, a test plan and a
back-out plan (`ChangeRequest.gate()`), and the release workflow will not publish unless
the full test suite passes on the tagged commit.

## Release management

`vX.Y.Z` tag → gate (tests, version check) → container image to GHCR → SBOM → release notes
from `CHANGELOG.md`.

<!-- SPDX-License-Identifier: MIT -->
