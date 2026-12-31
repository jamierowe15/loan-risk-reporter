# BAT-01 · Batch failure

**Trigger:** a job in LRRNIGHT ends RC > 4 (successors are held), LRRRPT has not ended by
03:30, or LRRRECON reports breaks.

## Triage

| Symptom | Likely cause | Check |
|---|---|---|
| LNRISK RC 16, `E001 OPEN LOANIN FAILED` | Input data set missing or not cataloged | Did the file transfer land? `3.4` on `LRR.LOANS` |
| LNRISK RC 16, `E002 READ ERROR` | Wrong record format / length | LRECL must be 80, RECFM FB |
| SORT `ICE043A` | Input not a multiple of LRECL | Truncated transfer - check the transfer manifest |
| LRRRECON RC 12 | Batch and online disagree | `RECON.json` - which rating breaks? |
| RC 4 with many rejects | Bad vendor file | REJOUT reasons; `BatchRejectsSpike` alert |

## Restore

1. Fix the cause (re-request the file, correct the data set attributes).
2. Restart: LRRBATCH is rerunnable from **STEP005** (it deletes its own work data sets).
3. In CA-7, release the held successors once the failed job completes.

## Validate

- LRRRECON: `BREAKS=0`
- Rejected count in line with the previous night
- Dashboard *Mainframe batch* tab shows every job COMPLETE

## Communicate

Tell the risk reporting team if reports will miss 06:00, with a new time.

<!-- SPDX-License-Identifier: MIT -->
