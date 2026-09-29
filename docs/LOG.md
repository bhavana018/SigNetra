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

---

## 2026-09-29 · Phase 2 (Architecture)

* **Author:** Lead Engineer
* **Phase:** Phase 2 (Architecture)
* **Status:** Complete · Approved at gate-2 (29 Sep) · Merged to main

### 1. What Changed
* Created repository structure matching SPEC §3 (`sigcore/`, `server/`, `config/`, `data/`, `tests/`, `web/`).
* Generated pinned `requirements.txt` with exact versions installed in `.venv`.
* Implemented `sigcore/schema.py` exactly per SPEC §4 (`Param` with `Uncertainty`, `Verification` with tiers, `SignalResult`, `Provenance`, `AnalysisResult`).
* Implemented `sigcore/stage.py` stage interface (`BaseStage`, `StageResult`).
* Implemented `sigcore/audit.py` append-only JSON Lines audit log with path sanitization (`data/results/<case_id>/audit.jsonl`).
* Implemented `config/signetra.yaml` containing tunable thresholds, catalogues, mode profiles, and limits.
* Implemented `sigcore/config.py` with `yaml.safe_load` and SHA-256 provenance calculation.
* Implemented `sigcore/invariants.py` enforcing physical and mathematical bounds per SPEC §11.
* Implemented `sigcore/pipeline.py` for DAG stage orchestration and partial re-runs.
* Implemented `server/app.py` FastAPI server bound strictly to `127.0.0.1` with `/api/health`, `/api/system`, `/api/audit/{case_id}`, and `/api/files` streaming upload.
* Scaffolded React + Vite + TypeScript frontend in `web/` with `@fontsource/space-grotesk` and `@fontsource/jetbrains-mono` offline bundled fonts, `theme.ts` with UI_SPEC §1 tokens, `StatusChip` component (UI_SPEC §2), `AppFrame` (dual classification banners + header), and `HomePage` matching `docs/ui/1-home.html`.
* Created `docs/architecture.md` with Mermaid architecture and pipeline execution DAG diagrams.
* Recorded Decision D-005 in `docs/DECISIONS.md`.

### 2. What Was Tested
* **Unit Tests (`pytest -v`):** 6 tests passed in 0.14s:
  * `test_schema_round_trip`: Full serialization and deserialization of `AnalysisResult`.
  * `test_audit_log_append_only`: Append-only writes and sequential reads.
  * `test_config_safe_load`: Safe YAML parsing, presence of catalogues, and 64-char hex SHA-256.
  * `test_server_endpoints`: Health and system info responses.
  * `test_pipeline_execution_and_partial_rerun`: Step execution and resume from step $n$.
  * `test_invariants_enforcement`: Validation of bandwidth, sample rate, and uncertainty sanity checks.
* **Server Runtime Test:** Ran Uvicorn on `127.0.0.1:8000` in the background and verified:
  * `GET http://127.0.0.1:8000/api/health` returned `{"status": "ok", "offline": true, "engine_version": "0.1.0"}`.
  * `GET http://127.0.0.1:8000/api/system` returned engine info, bind host, config hash, and catalogue sizes.
* **Frontend Offline Build Test:** Executed `npm run build` in `web/`. Successfully produced production bundle in 77ms with all typography assets (`.woff2` / `.woff`) packaged locally with strict air-gap CSP.

### 3. What Is Still Open
* Gate 2 approval.
* Phase 3 Slice 3A implementation (Real-Signal Engine with FSK demodulator and DWD RTTY off-air decode).


### 2026-09-29
**Phase**: 3 (Fix / change request)
**Changes**:
- Executed `/change` for the UI header to dynamically show "MODEL HASH ✓" or "MODEL · none" based on actual presence and hash of the model in `data/models/`.
- Modified `server/app.py` `/api/system` endpoint to compute `model_hash_valid` dynamically by hashing the files in `data/models/`.
- Modified `web/src/pages/HomePage.tsx` to conditionally render the chips. Confirmed that ENGINE, CATALOGUE, and OFFLINE are read from `/api/system`.
**Tests**: Re-loaded UI to verify it shows "MODEL · none" when no model is present.
**Status**: Header fix committed to `change/ui-model-hash`.

### Phase 3 Slice A
- Built `sigcore/io/reader.py` for WAV intake and format sniffing.
- Built `sigcore/params/estimator.py` using instantaneous frequency and FFT-based autocorrelation to estimate FSK baud rate and shift.
- Built `sigcore/demod/fsk.py` to demodulate 2FSK into soft LLRs and hard bits with a symbol-centered sampling window.
- Built `sigcore/protocols/rtty_ita2.py` for Baudot/ITA2 decoding across both polarities, providing a SOFT check based on start/stop framing ratio and text plausibility.
- Built `sigcore/modes.py` to match transmission parameters to the known config profiles.
- Wrote `cli.py` to orchestrate these into an end-to-end analysis producing JSON output compliant with SPEC §4.
- Added and passed `tests/test_slice_3a.py` to verify accuracy on synthetic 50/450 and 45.45/170 RTTY, plus a pure noise rejection case.
