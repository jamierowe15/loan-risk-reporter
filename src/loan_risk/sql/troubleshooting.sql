-- SPDX-License-Identifier: MIT
-- Read-only queries for production-support triage.
-- Run as the lrr_readonly role (see resilience/postgres/roles.sql): SELECT only, no writes.

-- 1. Did the last batch load finish, and how many records were rejected?
SELECT source, records_read, records_loaded, records_rejected, finished_at
FROM run_log ORDER BY finished_at DESC LIMIT 5;

-- 2. Why were records rejected?
SELECT reasons, occurrences FROM v_rejection_reasons ORDER BY occurrences DESC;

-- 3. Reconcile: loaded + rejected must equal records read.
SELECT records_read, records_loaded + records_rejected AS accounted_for
FROM run_log ORDER BY finished_at DESC LIMIT 1;

-- 4. Loans drawn over their limit (control exception).
SELECT loan_id, borrower_id, balance, credit_limit FROM loans WHERE over_limit;

-- 5. Largest single-borrower exposures.
SELECT borrower_id, loan_count, ead FROM v_borrower_concentration ORDER BY ead DESC LIMIT 10;
