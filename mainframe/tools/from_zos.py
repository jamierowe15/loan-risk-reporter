# SPDX-License-Identifier: MIT
"""Turn a data set downloaded from z/OS in text mode back into fixed-length records.

Text downloads arrive as one line per record with trailing blanks trimmed; the
reconciliation reads RECFM=FB records, so each line is padded back to LRECL.

  python mainframe/tools/from_zos.py SUMMARY.txt 80 LNRISK.SUM
"""

from __future__ import annotations

import sys
from pathlib import Path


def main() -> int:
    src, lrecl, dst = Path(sys.argv[1]), int(sys.argv[2]), Path(sys.argv[3])
    lines = [line.rstrip("\r\n") for line in src.read_text(encoding="ascii").splitlines()]
    records = [line[:lrecl].ljust(lrecl) for line in lines if line.strip()]
    dst.write_bytes("".join(records).encode("ascii"))
    print(f"{src.name}: {len(records)} records of {lrecl} bytes -> {dst}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
