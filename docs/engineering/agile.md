# Agile delivery

Work is planned as **user stories** (issue form) with acceptance criteria in
Given / When / Then form.

## Example

> **As a** credit risk manager, **I want** borrowers above 5% of total exposure flagged,
> **so that** concentration risk is escalated the same day.
>
> - **Given** a loan book where one borrower holds 8% of EAD
> - **When** the batch runs
> - **Then** the borrower appears in `/api/v1/exceptions` and on the dashboard as a breach

The acceptance criteria became `test_concentration_breach_detected` in `tests/test_report.py`.

## Definition of ready

- Value and user are clear · acceptance criteria are testable · dependencies known

## Definition of done

- Code reviewed · tests written and green in CI · docs and CHANGELOG updated
- Deployed by the pipeline and visible on the dashboard

<!-- SPDX-License-Identifier: MIT -->
