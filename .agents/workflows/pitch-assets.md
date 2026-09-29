---
description: Export clean screenshots, plots and the exact numbers the pitch deck needs
---

# /pitch-assets

Output everything into `docs/pitch/`. These go on the six SIH idea slides, so
they must be true, current and readable when shrunk.

1. Screenshots (1920×1080, dark theme, no browser chrome):
   - `01_workspace_real_dwd.png` — the real DWD RTTY file: Summary with mode
     banner, CONSISTENT tier with its framing numbers, decoded text visible.
   - `02_fs_inference.png` — header-stripped version: ranked sample-rate
     candidates with the true one highlighted.
   - `03_powerlaw_lines.png` — x²/x⁴/x⁸ line plots separating QPSK from 8PSK.
   - `04_rank_deficiency.png` — rank-deficiency plot finding the interleaver
     width.
   - `05_frame_raster.png` — frame raster with header/payload columns marked.
   - `06_conflict_unknown.png` — one CONFLICT and one UNKNOWN example.
   - `07_ground_truth_panel.png` — synthetic file, truth vs estimate.
2. Copy from `docs/benchmark/`: accuracy vs SNR, reliability diagram,
   verified-rate vs SNR.
3. Write `docs/pitch/numbers.md`: each headline number, its exact value, the
   benchmark commit and the command that produced it. Include the
   false-VERIFIED count and the test-set size.
4. Write `docs/pitch/architecture.md` with a Mermaid diagram of the pipeline
   stages (SPEC §3/§5), and render it to `architecture.png`.
5. Record a 2–3 minute screen capture script (`demo_script.md`): the order of
   clicks for the demo video, starting with the real DWD file.

No number goes into `numbers.md` unless it appears in `docs/benchmark/results.json`
or a logged `/verify-dsp` run.
