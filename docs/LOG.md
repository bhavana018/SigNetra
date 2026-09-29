# SigNetra — Engineering Session Log

## 2026-09-29 · Phase 1 (Research) & Phase 1.5 (Verification)

* **Author:** Lead Engineer
* **Phase:** Phase 1 (Research) & Phase 1.5 (Verification)
* **Status:** Complete · Ready for Gate 1 / 1.5 Review

### 1. What Changed
* Created `docs/RESEARCH.md` mapping all 12 core requirements from `docs/PROBLEM_STATEMENT.md` to `docs/SPEC.md`, competitive analysis against existing tools (GNU Radio, inspectrum, SigDigger, URH, IQEngine, PROCITEC go2signals), and identified open risks.
* Created `docs/VERIFICATION.md` detailing the licensing audit (BSD/MIT/Apache-2.0, zero viral copyleft), pre-compiled binary wheel verification for macOS arm64/Apple Silicon, and verified citations for hard-coded presets (DWD RTTY, ITA2 S.4, CCSDS 131.0-B-3, $K=7$ polynomials).
* Created `docs/DECISIONS.md` recording ADRs D-001 (Pure Python DSP over C++), D-002 (Defense supply-chain licensing policy), D-003 (Standards presets freeze), and D-004 (Deadline risk register and mitigations).
* Initialized local virtual environment `.venv/`.
* Created and executed `scripts/verify_rtty_synth.py` to prove synthetic signal generation and I/Q stereo WAV readback.

### 2. What Was Tested
* **Synthetic RTTY Generation & Readback Smoke Test:** Ran `python3 scripts/verify_rtty_synth.py`. Generated 9,120 stereo IQ samples of 50 Baud / 450 Hz RTTY ("RYRY") at $f_s = 12,000$ Hz to `data/test_rtty_50_450.wav`. Read back and confirmed:
  * Channels = 2 (stereo IQ)
  * Sample rate = 12,000 Hz
  * Average signal power = 0.6400
  * Mark tone magnitude at $-225$ Hz = 0.5120
  * Space tone magnitude at $+225$ Hz = 0.0960
  * Off-band tone suppression at 1000 Hz = 55.3 dB
* **Platform Compatibility & Licensing:** Executed dry-run resolution of all Python dependencies against PyPI cache (`pip install --dry-run`). Confirmed all packages have pre-compiled wheels for macOS arm64 and adhere to permissive licensing (no AGPL/GPL).
* **Air-Gap Verification:** Confirmed zero external network dependencies, no API keys, and offline typography via bundled `@fontsource` packages.

### 3. What Is Still Open
* Phase 2 Architecture: Scaffold repository structure (`sigcore/`, `server/`, `web/`, `config/`), generate OpenAPI contract, pin `requirements.txt` with hashes, and create Mermaid architecture diagram.
* Installation approval: Pending user approval to install pinned Python packages into `.venv` and initialize frontend dependencies.
* Off-air real recording: Capture 120 s off-air DWD RTTY recording via KiwiSDR with human provenance sidecar.
