       IDENTIFICATION DIVISION.
       PROGRAM-ID.    LNRISK.
       AUTHOR.        JAMIE ROWE.
      *================================================================*
      * LNRISK - LOAN EXPECTED-LOSS BATCH                              *
      *                                                                *
      * EL = PD X LGD X EAD      EAD = BALANCE + 0.75 X UNDRAWN LIMIT  *
      *                                                                *
      * INPUT : LOANIN  LOAN MASTER, SORTED BY LOAN-ID  FB  LRECL=80   *
      * OUTPUT: RPTOUT  PRINT REPORT                    FB  LRECL=133  *
      *         REJOUT  REJECTED RECORDS + REASON       FB  LRECL=120  *
      *         SUMOUT  TOTALS BY RATING (RECONCILE)    FB  LRECL=80   *
      * RC    : 0 = CLEAN RUN                                          *
      *         4 = RUN COMPLETE, REJECTS WRITTEN (WARNING)            *
      *        16 = FILE ERROR (ABEND CONDITION)                       *
      *----------------------------------------------------------------*
      * EDIT CHECKS MATCH THE ONLINE (PYTHON) VALIDATION RULES SO THE  *
      * RECONCILIATION STEP CAN PROVE BOTH ENGINES AGREE TO THE CENT.  *
      *================================================================*
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT LOAN-FILE ASSIGN TO LOANIN
               ORGANIZATION IS SEQUENTIAL
               FILE STATUS IS WS-LOAN-FS.
           SELECT RPT-FILE  ASSIGN TO RPTOUT
               ORGANIZATION IS SEQUENTIAL
               FILE STATUS IS WS-RPT-FS.
           SELECT REJ-FILE  ASSIGN TO REJOUT
               ORGANIZATION IS SEQUENTIAL
               FILE STATUS IS WS-REJ-FS.
           SELECT SUM-FILE  ASSIGN TO SUMOUT
               ORGANIZATION IS SEQUENTIAL
               FILE STATUS IS WS-SUM-FS.

       DATA DIVISION.
       FILE SECTION.
       FD  LOAN-FILE
           RECORD CONTAINS 80 CHARACTERS.
           COPY LOANREC.

       FD  RPT-FILE
           RECORD CONTAINS 133 CHARACTERS.
       01  RPT-REC                     PIC X(133).

       FD  REJ-FILE
           RECORD CONTAINS 120 CHARACTERS.
       01  REJ-REC.
           05  REJ-DATA                PIC X(80).
           05  REJ-REASON              PIC X(40).

       FD  SUM-FILE
           RECORD CONTAINS 80 CHARACTERS.
       01  SUM-REC.
           05  SUM-RATING              PIC X(01).
           05  SUM-COUNT               PIC 9(07).
           05  SUM-EAD                 PIC 9(13)V99.
           05  SUM-EL                  PIC 9(13)V99.
           05  FILLER                  PIC X(42).

       WORKING-STORAGE SECTION.
       01  WS-FILE-STATUS.
           05  WS-LOAN-FS              PIC XX.
               88  LOAN-OK             VALUE '00'.
               88  LOAN-EOF            VALUE '10'.
           05  WS-RPT-FS               PIC XX.
           05  WS-REJ-FS               PIC XX.
           05  WS-SUM-FS               PIC XX.

       01  WS-SWITCHES.
           05  WS-EOF-SW               PIC X        VALUE 'N'.
               88  END-OF-LOANS                     VALUE 'Y'.

       01  WS-COUNTERS.
           05  WS-READ                 PIC 9(07)    COMP-3 VALUE 0.
           05  WS-ACCEPTED             PIC 9(07)    COMP-3 VALUE 0.
           05  WS-REJECTED             PIC 9(07)    COMP-3 VALUE 0.

       01  WS-WORK.
           05  WS-REASON               PIC X(40).
           05  WS-LAST-KEY             PIC X(06)    VALUE LOW-VALUES.
           05  WS-PD                   PIC 9V9999   COMP-3.
           05  WS-LGD                  PIC 9V99     COMP-3.
           05  WS-UNDRAWN              PIC S9(11)V99 COMP-3.
           05  WS-EAD                  PIC S9(11)V99 COMP-3.
           05  WS-EL                   PIC S9(11)V99 COMP-3.
           05  WS-IX                   PIC 9        COMP.

       01  WS-TOTALS.
           05  WS-RATING-TOT OCCURS 5 TIMES.
               10  WS-T-COUNT          PIC 9(07)    COMP-3.
               10  WS-T-EAD            PIC 9(13)V99 COMP-3.
               10  WS-T-EL             PIC 9(13)V99 COMP-3.
           05  WS-G-EAD                PIC 9(13)V99 COMP-3 VALUE 0.
           05  WS-G-EL                 PIC 9(13)V99 COMP-3 VALUE 0.

       01  WS-RATINGS                  PIC X(05)    VALUE 'ABCDE'.

      *---------------------------------------------------------------*
      * REPORT LINES                                                  *
      *---------------------------------------------------------------*
       01  HDR-1.
           05  FILLER   PIC X(01)  VALUE '1'.
           05  FILLER   PIC X(09)  VALUE 'LNRISK'.
           05  FILLER   PIC X(31)
                        VALUE 'LOAN EXPECTED-LOSS REPORT'.
           05  FILLER   PIC X(92)  VALUE SPACES.
       01  HDR-2.
           05  FILLER   PIC X(01)  VALUE '0'.
           05  FILLER   PIC X(08)  VALUE 'LOAN ID'.
           05  FILLER   PIC X(08)  VALUE 'BORROWR'.
           05  FILLER   PIC X(15)  VALUE 'TYPE'.
           05  FILLER   PIC X(04)  VALUE 'RTG'.
           05  FILLER   PIC X(13)  VALUE 'COLLATERAL'.
           05  FILLER   PIC X(20)  VALUE '                 EAD'.
           05  FILLER   PIC X(20)  VALUE '       EXPECTED LOSS'.
           05  FILLER   PIC X(44)  VALUE SPACES.
       01  DTL-LINE.
           05  FILLER   PIC X(01)  VALUE ' '.
           05  DL-LOAN  PIC X(08).
           05  DL-BORR  PIC X(08).
           05  DL-TYPE  PIC X(15).
           05  DL-RTG   PIC X(04).
           05  DL-COLL  PIC X(13).
           05  DL-EAD   PIC Z,ZZZ,ZZZ,ZZZ,ZZ9.99.
           05  DL-EL    PIC Z,ZZZ,ZZZ,ZZZ,ZZ9.99.
           05  FILLER   PIC X(44)  VALUE SPACES.
       01  TOT-LINE.
           05  FILLER   PIC X(01)  VALUE '0'.
           05  TL-LABEL PIC X(20).
           05  TL-COUNT PIC ZZZ,ZZ9.
           05  FILLER   PIC X(21)  VALUE SPACES.
           05  TL-EAD   PIC Z,ZZZ,ZZZ,ZZZ,ZZ9.99.
           05  TL-EL    PIC Z,ZZZ,ZZZ,ZZZ,ZZ9.99.
           05  FILLER   PIC X(44)  VALUE SPACES.

       PROCEDURE DIVISION.
       0000-MAIN.
           PERFORM 1000-INITIALISE
           PERFORM 2000-PROCESS UNTIL END-OF-LOANS
           PERFORM 3000-FINALISE
           STOP RUN.

       1000-INITIALISE.
           INITIALIZE WS-TOTALS
           OPEN INPUT  LOAN-FILE
           IF NOT LOAN-OK
               DISPLAY 'LNRISK E001 OPEN LOANIN FAILED FS=' WS-LOAN-FS
               MOVE 16 TO RETURN-CODE
               STOP RUN
           END-IF
           OPEN OUTPUT RPT-FILE REJ-FILE SUM-FILE
           WRITE RPT-REC FROM HDR-1
           WRITE RPT-REC FROM HDR-2
           PERFORM 8000-READ-LOAN.

       2000-PROCESS.
           ADD 1 TO WS-READ
           PERFORM 2100-EDIT
           IF WS-REASON = SPACES
               PERFORM 2200-CALCULATE
               PERFORM 2300-ACCUMULATE
               PERFORM 2400-PRINT-DETAIL
               MOVE LR-LOAN-ID TO WS-LAST-KEY
               ADD 1 TO WS-ACCEPTED
           ELSE
               MOVE LOAN-REC  TO REJ-DATA
               MOVE WS-REASON TO REJ-REASON
               WRITE REJ-REC
               ADD 1 TO WS-REJECTED
           END-IF
           PERFORM 8000-READ-LOAN.

      *---------------------------------------------------------------*
      * EDIT CHECKS - FIRST FAILURE WINS                              *
      *---------------------------------------------------------------*
       2100-EDIT.
           MOVE SPACES TO WS-REASON
           EVALUATE TRUE
               WHEN LR-LOAN-ID(1:1) NOT = 'L'
                 OR LR-LOAN-ID(2:5) NOT NUMERIC
                   MOVE 'INVALID LOAN ID'             TO WS-REASON
               WHEN LR-LOAN-ID = WS-LAST-KEY
                   MOVE 'DUPLICATE KEY'               TO WS-REASON
               WHEN LR-BORROWER-ID(1:1) NOT = 'B'
                 OR LR-BORROWER-ID(2:5) NOT NUMERIC
                   MOVE 'INVALID BORROWER ID'         TO WS-REASON
               WHEN NOT LR-TYPE-VALID
                   MOVE 'INVALID BORROWER TYPE'       TO WS-REASON
               WHEN NOT LR-PROV-VALID
                   MOVE 'UNKNOWN PROVINCE'            TO WS-REASON
               WHEN NOT LR-RATING-VALID
                   MOVE 'INVALID RISK RATING'         TO WS-REASON
               WHEN NOT LR-COLL-VALID
                   MOVE 'UNKNOWN COLLATERAL'          TO WS-REASON
               WHEN LR-BALANCE-X NOT NUMERIC
                   MOVE 'BALANCE NOT NUMERIC'         TO WS-REASON
               WHEN LR-LIMIT-X NOT NUMERIC
                 OR LR-LIMIT = ZERO
                   MOVE 'CREDIT LIMIT INVALID'        TO WS-REASON
               WHEN LR-ORIG-DATE-X NOT NUMERIC
                 OR LR-MAT-DATE-X  NOT NUMERIC
                   MOVE 'DATE NOT NUMERIC'            TO WS-REASON
               WHEN FUNCTION TEST-DATE-YYYYMMDD(LR-ORIG-DATE) NOT = 0
                 OR FUNCTION TEST-DATE-YYYYMMDD(LR-MAT-DATE)  NOT = 0
                   MOVE 'INVALID CALENDAR DATE'       TO WS-REASON
               WHEN LR-MAT-DATE NOT > LR-ORIG-DATE
                   MOVE 'MATURITY NOT AFTER ORIGINATION' TO WS-REASON
           END-EVALUATE.

       2200-CALCULATE.
           EVALUATE LR-RATING
               WHEN 'A'  MOVE 0.0050 TO WS-PD
               WHEN 'B'  MOVE 0.0150 TO WS-PD
               WHEN 'C'  MOVE 0.0400 TO WS-PD
               WHEN 'D'  MOVE 0.1000 TO WS-PD
               WHEN 'E'  MOVE 0.2500 TO WS-PD
           END-EVALUATE
           EVALUATE LR-COLLATERAL
               WHEN 'RealEstate'   MOVE 0.25 TO WS-LGD
               WHEN 'Equipment'    MOVE 0.40 TO WS-LGD
               WHEN 'Receivables'  MOVE 0.45 TO WS-LGD
               WHEN 'Unsecured'    MOVE 0.65 TO WS-LGD
           END-EVALUATE
           COMPUTE WS-UNDRAWN = LR-LIMIT - LR-BALANCE
           IF WS-UNDRAWN < ZERO
               MOVE ZERO TO WS-UNDRAWN
           END-IF
           COMPUTE WS-EAD ROUNDED = LR-BALANCE + (0.75 * WS-UNDRAWN)
           COMPUTE WS-EL  ROUNDED = WS-PD * WS-LGD * WS-EAD.

       2300-ACCUMULATE.
           COMPUTE WS-IX = FUNCTION ORD(LR-RATING)
                         - FUNCTION ORD('A') + 1
           ADD 1      TO WS-T-COUNT(WS-IX)
           ADD WS-EAD TO WS-T-EAD(WS-IX) WS-G-EAD
           ADD WS-EL  TO WS-T-EL(WS-IX)  WS-G-EL.

       2400-PRINT-DETAIL.
           MOVE LR-LOAN-ID       TO DL-LOAN
           MOVE LR-BORROWER-ID   TO DL-BORR
           MOVE LR-BORROWER-TYPE TO DL-TYPE
           MOVE LR-RATING        TO DL-RTG
           MOVE LR-COLLATERAL    TO DL-COLL
           MOVE WS-EAD           TO DL-EAD
           MOVE WS-EL            TO DL-EL
           WRITE RPT-REC FROM DTL-LINE.

       3000-FINALISE.
           PERFORM VARYING WS-IX FROM 1 BY 1 UNTIL WS-IX > 5
               STRING 'RATING ' WS-RATINGS(WS-IX:1) ' TOTAL'
                      DELIMITED BY SIZE INTO TL-LABEL
               MOVE WS-T-COUNT(WS-IX) TO TL-COUNT
               MOVE WS-T-EAD(WS-IX)   TO TL-EAD
               MOVE WS-T-EL(WS-IX)    TO TL-EL
               WRITE RPT-REC FROM TOT-LINE
               MOVE SPACES            TO SUM-REC
               MOVE WS-RATINGS(WS-IX:1) TO SUM-RATING
               MOVE WS-T-COUNT(WS-IX) TO SUM-COUNT
               MOVE WS-T-EAD(WS-IX)   TO SUM-EAD
               MOVE WS-T-EL(WS-IX)    TO SUM-EL
               WRITE SUM-REC
           END-PERFORM
           MOVE 'PORTFOLIO TOTAL'     TO TL-LABEL
           MOVE WS-ACCEPTED           TO TL-COUNT
           MOVE WS-G-EAD              TO TL-EAD
           MOVE WS-G-EL               TO TL-EL
           WRITE RPT-REC FROM TOT-LINE
           MOVE SPACES                TO SUM-REC
           MOVE 'T'                   TO SUM-RATING
           MOVE WS-ACCEPTED           TO SUM-COUNT
           MOVE WS-G-EAD              TO SUM-EAD
           MOVE WS-G-EL               TO SUM-EL
           WRITE SUM-REC
           CLOSE LOAN-FILE RPT-FILE REJ-FILE SUM-FILE
           DISPLAY 'LNRISK I001 RECORDS READ     ' WS-READ
           DISPLAY 'LNRISK I002 RECORDS ACCEPTED ' WS-ACCEPTED
           DISPLAY 'LNRISK I003 RECORDS REJECTED ' WS-REJECTED
           IF WS-REJECTED > 0
               MOVE 4 TO RETURN-CODE
           ELSE
               MOVE 0 TO RETURN-CODE
           END-IF.

       8000-READ-LOAN.
           READ LOAN-FILE
               AT END SET END-OF-LOANS TO TRUE
           END-READ
           IF NOT LOAN-OK AND NOT LOAN-EOF
               DISPLAY 'LNRISK E002 READ ERROR FS=' WS-LOAN-FS
               MOVE 16 TO RETURN-CODE
               STOP RUN
           END-IF.
      * SPDX-License-Identifier: MIT
