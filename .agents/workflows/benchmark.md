---
description: Run the full benchmark grid and regenerate the plots and JSON the Benchmark page reads
---

# /benchmark

1. Run `python scripts/run_benchmark.py` with the grid in SPEC §7. Use a fixed,
   recorded seed. If the full grid is too slow, reduce N per point but never
   below 50, and record the N used.
2. Write to `docs/benchmark/`:
   - `results.json` (all metrics, git commit, command, seed, N, runtime)
   - `amc_accuracy_vs_snr.png`, `confusion_low.png`, `confusion_mid.png`,
     `confusion_high.png`
   - `reliability_diagram.png` (with ECE in the title)
   - `symbol_rate_error_vs_snr.png`, `verified_rate_vs_snr.png`,
     `abstain_rate_vs_snr.png`
   - `fs_inference_topk.png`, `sniff_accuracy.png`
3. Print a summary table: accuracy at 0/10/20 dB, QPSK↔8PSK confusion at
   ≥ 10 dB, ECE, verified-decode rate at 10 dB, **false-VERIFIED count**,
   median runtime per file.
4. Compare against SPEC §12 thresholds; mark each PASS/FAIL.
5. Check the web Benchmark page loads `results.json` and shows the same numbers.

Every number in the slides must come from this output. Note in `docs/LOG.md`
which commit produced the numbers used in the pitch.
