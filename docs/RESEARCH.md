# SigNetra — Research & Requirements Traceability (Phase 1)

**Project:** SigNetra (Team GEN63)  
**Problem Statement:** Smart India Hackathon 2026 · PS SIH26147 (NTRO)  
**Document Status:** Approved at gate-1 (29 Sep) · Phase 1 Deliverable  

---

## 1. Problem Statement Traceability Matrix

The table below maps every requirement from `docs/PROBLEM_STATEMENT.md` to `docs/SPEC.md`, noting the implementation status and mechanism.

| # | PS Requirement Text | SPEC Section | Status | Implementation Mechanism & Handling |
|---|---|---|---|---|
| **1** | Automated analysis of `.IQ` and `.wav` files | §5.1, §4, §8 | **Covered** | Dual-path ingest: native RIFF parser for `.wav` (handles multi-chunk KiwiSDR metadata); 7-candidate scored sniffer (`cu8`, `cs8`, `cs16le/be`, `cs32le`, `cf32le`, `cf64le`) for headerless `.iq`/`.bin`. |
| **2** | Identification of sampling rate / frequency ($f_s$) | §5.1, §5.2 | **Covered** | If present, read from file header (`source=file_header`). If headerless, **blind sample-rate inference** matching measured symbol rate/shift against standard baud lattice ($[45.45, 50, \dots, 250000]$ Bd) and common capture rates. Status remains `ESTIMATED`. |
| **3** | Parameter extraction: Modulation type identification | §5.5 | **Covered** | Three-tier classification: Stage A explainable rules (power-law lines $x^2, x^4, x^8$, inst-frequency histogram, cumulants $C_{20}\dots C_{63}$); Stage B calibrated `HistGradientBoostingClassifier`; Stage C order refinement. Abstains to `UNKNOWN` if $p < 0.60$; surfaces `CONFLICT` if rules and classifier disagree. |
| **4** | Parameter extraction: Bandwidth, SNR, CFO, Symbol rate | §5.4 | **Covered** | Occupied BW (99%, −3 dB, −20 dB via Welch PSD); Dual SNR (M2M4 moments + in-band PSD); CFO ($n$-th power spectral peak / tone midpoint); Symbol rate (Oerder-Meyr for linear, transition-interval GCD histogram for FSK). All carry $\pm$ uncertainty and 95% CI. |
| **5** | Demodulate signals (FSK, PSK, QAM) | §5.6 | **Covered** | FSK: FM discriminator + histogram k-means tone clustering + clock recovery. PSK/QAM: RRC matched filter + Gardner/M&M timing recovery + Costas/decision-directed carrier loop. Gated constellation display (shown only when timing/carrier locked; otherwise displays lock error metric). |
| **6** | De-interleaving (Block, Convolutional, Diagonal, Pseudo-Random) | §5.7 | **Covered** | Explicit catalogue of interleavers with mathematical parameters. **Blind estimation** via GF(2) rank-deficiency testing across matrix widths $w = 2\dots 64$. Hypothesis search pruned by rank deficiency statistics. |
| **7** | FEC (short-constrained conv Viterbi, RS block, Concatenated, LDPC) | §5.8 | **Covered** | Vectorized soft Viterbi ($K=7, r=1/2, (171, 133)_8$ with parity syndrome test); Reed-Solomon $(255, 223)$ via `reedsolo` trial decoding; Concatenated RS+Conv; LDPC regular $(3,6)$ min-sum BP with $H$ parity check. All report test statistic vs. random-data baseline. |
| **8** | Bit stream correlation (header and payload identification) | §5.9 | **Covered** | Sync-word search (CCSDS ASM `0x1ACFFC1D`, `0xEB90`, Barker-13, HDLC `0x7E`); autocorrelation blind frame period estimation; **frame raster visual** (columns with zero entropy identified as header; varying columns as payload); CRC-16/32 validation. |
| **9** | GUI-based model with feature visibility (waterfall, constellation) | §9, UI_SPEC, `docs/ui/` | **Covered** | 6-screen defense-grade analyst UI: Home, Check Format, Analysing, Summary, Evidence, Expert Workbench. Fully interactive Plotly waterfall with A/B cursors, lock quality metric plots, eye diagrams, bit rasters, and override capabilities. |
| **10** | Processing signals from multiple sensors, bands (HF, VHF, UHF), and locations | §4, §5.3, §6 | **Covered** | Per-case append-only audit trail and SHA-256 intake hashing. Automatic CFAR noise-floor thresholding and multi-signal spectral bounding boxes $(f_{lo}, f_{hi}, t_0, t_1)$ isolating signals across HF/VHF/UHF captures. |
| **11** | Model execution language ("GNU Radio, python, C++") | §3 | **Covered (Decided)** | Pure Python core (`sigcore/`) leveraging vectorised `numpy` and `scipy` rather than heavy C++ or external GNU Radio runtime blocks. Ensures 100% offline portability across Mac/Linux/Windows, zero native compilation breakage, and full auditability. |
| **12** | Multi-signal simultaneous end-to-end demodulation | §5.3 | **Partly** | Spectrogram CFAR bounding boxes isolate all signals on waterfall. User can click any boxed signal or use "Analyse Selection". Full concurrent background demodulation of all boxed signals scheduled for finale; Slices 3A/3B focus on primary/selected signal stream. |

---

## 2. Competitive Landscape: Existing Tools vs. SigNetra

| Tool | Core Strengths | Critical Gaps Addressed by SigNetra |
|---|---|---|
| **GNU Radio** | Industry standard DSP flowgraph engine with vast hardware SDR support. | Lacks automated blind parameter extraction; requires manual block wiring; heavy installation footprint; does not output structured forensic verification. |
| **inspectrum** | Fast, responsive UI for manual visual inspection of IQ files; excellent cursor measurements. | Entirely manual. Zero automated parameter estimation, zero automatic modulation classification, zero FEC/de-interleaving, and no automated bit recovery. |
| **SigDigger** | Interactive DSP analysis GUI with real-time spectrum and basic FSK/PSK demodulation. | Does not provide automated blind interleaver identification, GF(2) rank tests, deep FEC syndrome testing, or evidence-based provenance chains. |
| **URH (Universal Radio Hacker)** | Superb protocol reverse-engineering tool for IoT/ISM packets with auto-demodulation. | Relies on manual threshold tweaking; lacks blind GF(2) interleaver matrix estimation; lacks deep FEC support (LDPC, Reed-Solomon); no formal verification status tiers. |
| **IQEngine** | Web-first SigMF recording viewer with cloud-native waterfall rendering. | Purely an inspection and cataloging tool; does not perform blind parameter extraction, modulation classification, synchronization, or channel decoding. |
| **PROCITEC go2signals** | Military-grade automatic signal detection, classification, and production monitoring. | Proprietary, closed-source, extremely cost-prohibitive; cannot be embedded, extended, or audited by defense research teams. |

**What SigNetra Adds:**
1. **Verifiable Status Tiers:** Eliminates black-box guesses by categorizing every result into `VERIFIED` (hard check passed: CRC, sync word, re-encode BER), `CONSISTENT` (soft check: framing + language heuristics), `ESTIMATED` (with explicit $\pm$ uncertainty), or `CONFLICT`.
2. **Blind Mathematical Estimation:** GF(2) rank-deficiency test for interleaver width and standard baud-rate lattice inference for missing sample rates.
3. **Forensic Integrity:** Intake SHA-256 hashing, immutable append-only `audit.jsonl` log, exact seed-based reproducibility, and complete air-gap compliance (zero cloud/network calls).

---

## 3. Open Questions & Gaps for Hackathon Timeline

1. **KiwiSDR HF Propagation Dependency:** Real off-air HF signals (DWD 10100.8 kHz) depend on ionospheric conditions. *Decision:* Maintain verified secondary recordings (DWD 7646 kHz and NAVTEX 518 kHz) in the repository gallery with genuine human provenance metadata so live demo never depends on real-time atmospheric noise.
2. **Computational Budget for Real-Time Analysis:** Full hypothesis search across large interleaver widths and multi-candidate Viterbi branches can exceed the 20-second target. *Decision:* Prune hypotheses aggressively using the blind GF(2) rank test and parity syndrome check before invoking trial decoders.
