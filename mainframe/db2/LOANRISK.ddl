-- SPDX-License-Identifier: MIT
--=====================================================================
-- LOANRISK - Db2 for z/OS DDL for the loan risk tables
-- The PostgreSQL schema in src/loan_risk/db.py is the off-host twin of
-- this design; column names and types line up one to one.
--=====================================================================
SET CURRENT SQLID = 'LRRADM';

CREATE TABLESPACE LRRTS01 IN LRRDB01
       USING STOGROUP LRRSG01
       SEGSIZE 32 BUFFERPOOL BP0 LOCKSIZE ROW
       COMPRESS YES;

CREATE TABLE LRR.LOAN
      (LOAN_ID          CHAR(6)        NOT NULL,
       BORROWER_ID      CHAR(6)        NOT NULL,
       BORROWER_TYPE    VARCHAR(13)    NOT NULL,
       PROVINCE         CHAR(2)        NOT NULL,
       RISK_RATING      CHAR(1)        NOT NULL,
       COLLATERAL       VARCHAR(11)    NOT NULL,
       BALANCE          DECIMAL(12,2)  NOT NULL,
       CREDIT_LIMIT     DECIMAL(12,2)  NOT NULL,
       ORIGINATION_DATE DATE           NOT NULL,
       MATURITY_DATE    DATE           NOT NULL,
       PD               DECIMAL(6,4)   NOT NULL,
       LGD              DECIMAL(4,2)   NOT NULL,
       EAD              DECIMAL(14,2)  NOT NULL,
       EXPECTED_LOSS    DECIMAL(14,2)  NOT NULL,
       LOADED_TS        TIMESTAMP      NOT NULL WITH DEFAULT,
       CONSTRAINT LOAN_PK PRIMARY KEY (LOAN_ID),
       CONSTRAINT RATING_CK CHECK (RISK_RATING IN ('A','B','C','D','E')),
       CONSTRAINT DATES_CK  CHECK (MATURITY_DATE > ORIGINATION_DATE))
  IN LRRDB01.LRRTS01;

CREATE UNIQUE INDEX LRR.LOAN_IX1 ON LRR.LOAN (LOAN_ID);
CREATE INDEX LRR.LOAN_IX2 ON LRR.LOAN (BORROWER_ID);

-- Read-only access for production support triage
GRANT SELECT ON LRR.LOAN TO LRRSUPRT;
