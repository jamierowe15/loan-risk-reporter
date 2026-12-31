      *================================================================*
      * LOANREC - LOAN MASTER RECORD            RECFM=FB  LRECL=80     *
      * KEPT IN STEP WITH src/loan_risk/ingest.py  FIXED_LAYOUT        *
      *================================================================*
       01  LOAN-REC.
           05  LR-LOAN-ID              PIC X(06).
           05  LR-BORROWER-ID          PIC X(06).
           05  LR-BORROWER-TYPE        PIC X(13).
               88  LR-TYPE-VALID       VALUE 'Retail'
                                             'Commercial'
                                             'SmallBusiness'.
           05  LR-PROVINCE             PIC X(02).
               88  LR-PROV-VALID       VALUE 'ON' 'QC' 'BC' 'AB' 'MB'
                                             'SK' 'NS' 'NB' 'NL' 'PE'.
           05  LR-RATING               PIC X(01).
               88  LR-RATING-VALID     VALUE 'A' THRU 'E'.
           05  LR-COLLATERAL           PIC X(11).
               88  LR-COLL-VALID       VALUE 'RealEstate'
                                             'Equipment'
                                             'Receivables'
                                             'Unsecured'.
           05  LR-BALANCE-X            PIC X(12).
           05  LR-BALANCE    REDEFINES LR-BALANCE-X
                                       PIC 9(10)V99.
           05  LR-LIMIT-X              PIC X(12).
           05  LR-LIMIT      REDEFINES LR-LIMIT-X
                                       PIC 9(10)V99.
           05  LR-ORIG-DATE-X          PIC X(08).
           05  LR-ORIG-DATE  REDEFINES LR-ORIG-DATE-X
                                       PIC 9(08).
           05  LR-MAT-DATE-X           PIC X(08).
           05  LR-MAT-DATE   REDEFINES LR-MAT-DATE-X
                                       PIC 9(08).
           05  FILLER                  PIC X(01).
      * SPDX-License-Identifier: MIT
