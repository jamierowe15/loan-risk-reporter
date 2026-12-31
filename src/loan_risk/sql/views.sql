-- SPDX-License-Identifier: MIT
-- Reporting views. Portable SQL: runs unchanged on SQLite and PostgreSQL.

CREATE VIEW v_portfolio_summary AS
SELECT COUNT(*)                   AS loan_count,
       SUM(balance)               AS total_balance,
       SUM(ead)                   AS total_ead,
       SUM(expected_loss)         AS total_expected_loss,
       SUM(CASE WHEN over_limit THEN 1 ELSE 0 END) AS over_limit_count
FROM loans;

CREATE VIEW v_el_by_rating AS
SELECT risk_rating,
       COUNT(*)           AS loan_count,
       SUM(ead)           AS ead,
       SUM(expected_loss) AS expected_loss
FROM loans
GROUP BY risk_rating;

CREATE VIEW v_el_by_borrower_type AS
SELECT borrower_type,
       COUNT(*)           AS loan_count,
       SUM(ead)           AS ead,
       SUM(expected_loss) AS expected_loss
FROM loans
GROUP BY borrower_type;

CREATE VIEW v_el_by_province AS
SELECT province,
       COUNT(*)           AS loan_count,
       SUM(ead)           AS ead,
       SUM(expected_loss) AS expected_loss
FROM loans
GROUP BY province;

CREATE VIEW v_borrower_concentration AS
SELECT borrower_id,
       COUNT(*) AS loan_count,
       SUM(ead) AS ead
FROM loans
GROUP BY borrower_id;

CREATE VIEW v_top_exposures AS
SELECT loan_id, borrower_id, borrower_type, risk_rating, collateral, ead, expected_loss, risk_band
FROM loans
ORDER BY expected_loss DESC;

CREATE VIEW v_rejection_reasons AS
SELECT reasons, COUNT(*) AS occurrences
FROM rejections
GROUP BY reasons
