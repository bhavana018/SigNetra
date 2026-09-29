---
description: Run all DSP tests, invariant checks and a ground-truth smoke test, and report a pass/fail table
---

# /verify-dsp

1. Run `pytest -q` and capture the summary. If anything fails, list each
   failing test with a one-line reason.
2. Generate a fresh smoke set with a new seed: one file per catalogue
   modulation at SNR 5, 10 and 20 dB (AWGN), plus 3 pure-noise files and 2 files
   encoded with a code that is **not** in the catalogue.
3. Run the full pipeline on every file. Build this table (one row per file):

   | file | truth mod | est mod | status | truth sps | est sps | err % | fmt ok | verified | invariants |

4. Compute and print:
   - AMC accuracy at 10 and 20 dB
   - mean symbol-rate error
   - count of invariant violations
   - **false-VERIFIED count** (VERIFIED on noise, on out-of-catalogue files, or
     on any file whose decoded payload ≠ ground truth). **Must be 0.**
5. If the real DWD recording exists in `data/gallery/real/`, run it and print
   the verdict, decoded text (first 200 characters) and fs candidates.
6. Paste the table and summary into `docs/LOG.md` under today's date.

Do not summarise as "all tests pass". Show the table. If false-VERIFIED > 0,
stop everything else and fix that first.
