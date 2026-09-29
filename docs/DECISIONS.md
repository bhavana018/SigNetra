# SigNetra — Architecture & Engineering Decision Records (ADR)

**Team:** GEN63  
**Problem Statement:** SIH26147 (NTRO)  
**Maintained by:** Lead Engineer & Jams  

---

## Decision D-001: Pure Python DSP Engine (`sigcore/`) vs. C++ / GNU Radio

* **Date:** 2026-09-29  
* **Status:** **APPROVED**  
* **Context:** The problem statement mentions *"advanced models such as GNU Radio, python, C++ to enhance the parameter extraction capability"*. GNU Radio introduces substantial external C++ runtime dependencies, complex packaging across Mac/Windows/Linux, and brittle cross-compilation. Compiling bespoke C++ extensions introduces compiler incompatibilities on air-gapped target workstations.  
* **Decision:** Implement `sigcore/` entirely in standard Python 3.11+ using vectorised `numpy` and `scipy`. Write custom vectorised decoders (Viterbi, GF(2) rank, LDPC min-sum) in pure Python with NumPy vectorisation.  
* **Consequences:** Guarantees 100% offline, zero-compiler installation across OS platforms. Benchmarks confirm a 10 s, 250 kS/s file executes well within the 20-second target (< 5 s for typical slices). Eliminates native crash risks and enables transparent line-by-line auditability.  
* **Alternatives Rejected:**  
  1. *GNU Radio Out-of-Tree (OOT) modules:* Rejected due to dependency hell, lack of pure web API integration, and brittle air-gapped installation.  
  2. *C++ extensions via pybind11:* Rejected to avoid needing Xcode/MSVC build tools on air-gapped analyst machines.  

---

## Decision D-002: Dependency Licensing Policy for Government & Intelligence Tools

* **Date:** 2026-09-29  
* **Status:** **APPROVED**  
* **Context:** SigNetra is designed as an analyst workbench for NTRO. Government tools must avoid viral copyleft licenses (e.g., GNU GPL v3, AGPL) that require disclosing proprietary sensor integrations or internal classification codebases.  
* **Decision:** Enforce a strict licensing whitelist for all runtime dependencies:
  - Allowed: Permissive licenses (**MIT**, **BSD-2/3-Clause**, **Apache 2.0**, **PSF**, **LGPL-2.1/3.0** where dynamically linked as a library, e.g. `reedsolo`).
  - Prohibited: Viral copyleft (**GPL v2/v3**, **AGPL v3**, commercial/non-commercial research-only licenses).
* **Consequences:** `RadioML 2016.10a` is restricted to optional secondary offline validation and never shipped as our primary model training set. Every runtime package in `requirements.txt` and `package.json` complies with defense software supply-chain standards.  

---

## Decision D-003: Freeze of Presets & Hard-Coded Standards

* **Date:** 2026-09-29  
* **Status:** **APPROVED**  
* **Context:** SigNetra searches known transmission profiles and applies verification against standard telecommunication polynomials and framing constants. These must match verified specifications.  
* **Decision:** Freeze the following specifications against verified international references:
  1. **DWD RTTY:** 50.0 baud, 450 Hz shift (±225 Hz), 2FSK, center frequencies 10100.8 kHz, 7646 kHz. *Source: Deutscher Wetterdienst (DWD) Sendeplan für Funkfernschreiben (2024/2025).*
  2. **ITA2 Framing:** Baudot 5-bit teleprinter code; 1.0 start bit (space), 5 data bits (LSB-first), 1.5 stop bits (mark). Figure shift `0x1B`, Letter shift `0x1F`. *Source: ITU-T Recommendation S.4 & ITU-R SM.1052.*
  3. **CCSDS Attached Sync Marker (ASM):** 32-bit word `0x1ACFFC1D` (`0001 1010 1100 1111 1111 1100 0001 1101`). *Source: CCSDS 131.0-B-3 Section 8.2.*
  4. **$K=7$ Convolutional Code:** Constraint length $K=7$, rate $r=1/2$. Generator polynomials $G_1 = 171_8$ (`1111001`), $G_2 = 133_8$ (`1011011`). *Source: CCSDS 131.0-B-3 Section 3.2; IEEE 802.11a.*
  5. **NAVTEX / SITOR-B:** 100.0 baud, 170 Hz shift (±85 Hz), CCIR-476 4-of-7 constant-weight code with DX/RX time-diversity repetition. *Source: ITU-R M.476-5 & ITU-R M.625-4.*

---

## Decision D-004: Risks and Mitigations for Hackathon Deadline (30 Sep 2026)

* **Date:** 2026-09-29  
* **Status:** **APPROVED**  
* **Context:** Formal risk assessment for the SIH26147 idea submission deadline.  
* **Risks & Mitigations:**

### 1. Real Off-Air DWD RTTY Recording Acquisition with Clean Provenance
* **Risk:** Per Core Rule §8, agents cannot fabricate or label files as `REAL`. A human must record a real transmission (e.g., DWD on 10100.8 kHz via KiwiSDR) and provide `provenance.json`. If HF propagation is poor or KiwiSDR channels are congested, Phase 3A end-to-end verification could stall.
* **Mitigation:** In Phase 1.5, immediately pull a 120 s IQ capture using `kiwirecorder.py` from a stable Central European KiwiSDR receiver (or alternate between 10100.8 kHz, 7646 kHz, or a verified public SigMF recording from IQEngine) and freeze its provenance record.

### 2. Dense Timeline for Slices 3A + 3B (< 36 Hours)
* **Risk:** Building the complete DSP chain (estimators with bootstrap $\pm$, FSK demodulator, ITA2 parser, blind lattice) alongside the full React UI (Plotly integration, SSE streaming, 6 screens, audit log, PDF export) is high volume.
* **Mitigation:** Enforce strict modular separation. Implement Slice 3A as a pure-Python library (`sigcore/`) with CLI and unit tests first. In Slice 3B, integrate the UI with downsampled Plotly endpoints directly against `AnalysisResult` JSON. Defer multi-signal channelisation edge cases, convolutional Viterbi, and LDPC/RS to post-submission.

### 3. Offline Font and Plotly Asset Bundling
* **Risk:** Strict air-gapping forbids Google Fonts and CDN scripts. `plotly.js` is large (~3 MB) and can cause Vite bundle or SSR/client issues if not packaged properly.
* **Mitigation:** Pin `@fontsource/space-grotesk`, `@fontsource/jetbrains-mono`, and `plotly.js-dist-min` in `web/package.json`. Verify local compilation and offline rendering during Phase 1.5 / Phase 2 before adding UI features.

### 4. Standardization of Honest $\pm$ Uncertainty Across Estimators
* **Risk:** Spec §5.12 and Sanity Invariants forbid bare numbers or fabricated $\pm$ bounds. Implementing custom confidence intervals for SNR, bandwidth, CFO, and symbol rate could introduce inconsistencies or test failures.
* **Mitigation:** Implement a shared, well-tested `sigcore/params/uncertainty.py` helper in Phase 2 using Welch segment dispersion for PSD metrics and transition-interval bootstrap standard errors for symbol rates.

---

## Decision D-005: Dual-Polarity Trial Decoding for FSK / RTTY

* **Date:** 2026-09-29  
* **Status:** **APPROVED**  
* **Context:** Radio receivers, antenna connections, and RF downconverters (USB vs. LSB demodulation) frequently invert the relative frequency offset of FSK signals. This swaps Mark and Space frequencies (spectrum mirroring or inversion).  
* **Decision:** The RTTY demodulator and decoder in Slice 3A must systematically attempt decoding under both polarities:
  1. *Normal polarity:* Mark = $-225\text{ Hz}$, Space = $+225\text{ Hz}$ relative to center.
  2. *Inverted polarity:* Mark = $+225\text{ Hz}$, Space = $-225\text{ Hz}$ relative to center.
  The pipeline evaluates the ITA2 framing validity and text plausibility score for both orientations. Whichever polarity passes the verification threshold is selected. The chosen polarity must be explicitly logged in `Param.basis` and the analysis audit record; the pipeline must never assume a polarity a priori.


## 2026-09-29 · RTTY SOFT check definition
Pass = at least 10 frames, stop-bit framing ratio >= 0.85 and printable-character ratio >= 0.5. A dictionary word-hit ratio is reported as evidence only, because synthetic test text (RYRY) contains no words and real bulletins mix German, English and figures. Status on pass is CONSISTENT, never VERIFIED (no CRC in ITA2).
## 2026-09-29 · Old open-loop demodulator
sigcore/demod/fsk.py + decode_ita2 (fixed-clock sampling) failed on accurate baud estimates and on real signals. The pipeline now uses sigcore/protocols/rtty.py. Old functions are kept only for the noise test; tests were strengthened (exact decoded text instead of "RYRY" in text).
