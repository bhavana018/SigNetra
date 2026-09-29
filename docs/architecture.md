# SigNetra — System Architecture (Phase 2)

**Team:** GEN63 · Smart India Hackathon 2026 (PS SIH26147 - NTRO)  
**Security Model:** 100% Air-Gapped · Localhost (`127.0.0.1`) Only · Zero Runtime Telemetry / Cloud APIs  

---

## 1. High-Level System Architecture

```mermaid
graph TD
    classDef client fill:#0E1211,stroke:#7CE38B,stroke-width:2px,color:#ECEFEA;
    classDef server fill:#141A18,stroke:#7AA7FF,stroke-width:1.5px,color:#ECEFEA;
    classDef core fill:#0E1211,stroke:#F2B75C,stroke-width:1.5px,color:#ECEFEA;
    classDef storage fill:#0A0D0C,stroke:#1F2724,stroke-width:1.5px,color:#8C958F;

    subgraph Client ["Client Browser (Air-Gapped React + Vite)"]
        UI_FRAME["App Frame (Classification Banners + Header)"]
        SCREEN_HOME["1. Home (Intake, Queue, Samples)"]
        SCREEN_FMT["2. Check Format (Sniffer Scores & Baud Lattice)"]
        SCREEN_ANALYSE["3. Analysing (10-Step Progress & SSE Log)"]
        SCREEN_SUMM["4a. Summary (Fact Cards ± CI, Payload, Provenance)"]
        SCREEN_EVID["4b. Evidence (Method/Basis Table & 95% CI Derivations)"]
        SCREEN_EXPERT["4c. Expert (Waterfall, Eye, Lock Quality, Raster, Overrides)"]
        STATUS_CHIP["StatusChip (VERIFIED, CONSISTENT, ESTIMATED, CONFLICT)"]
    end

    subgraph Backend ["FastAPI Application (127.0.0.1:8000)"]
        API_ROUTER["API Router (Strict CORS, Upload Guards)"]
        SSE_STREAM["SSE Streamer (Step Events & Live Logs)"]
        PLOT_GEN["Downsampling & Diagnostic Plot Engine"]
        SEC_VALIDATOR["Untrusted File Validator (500 MB limit, UUID paths)"]
    end

    subgraph DSP_Core ["sigcore/ (Pure Python Engine - No Web Dependencies)"]
        INGEST["1. Ingest & Sniff (WAV RIFF, cu8/cs16/cf32 Scores)"]
        DETECT["2. Detect & Channelise (CFAR Noise Floor, Spectral Boxes)"]
        PARAMS["3. Parameter Estimation (Welch PSD BW, M2M4 SNR, Baud Lattice fs)"]
        AMC["4. Modulation Classification (Power-Law Lines, FSK Histogram, Cumulants)"]
        DEMOD["5. Demodulation (FSK Discriminator, PSK/QAM Gardner + Costas)"]
        FRAME["6. Framing & Sync (CCSDS ASM, Frame Period Autocorr, Raster)"]
        DEINT["7. De-interleave (GF-2 Rank Deficiency Test)"]
        FEC["8. FEC Decoding (Viterbi K=7, RS-255-223, LDPC Min-Sum)"]
        SPLIT["9. Bitstream Correlation (Header / Payload Entropy Split)"]
        VERIFY["10. Verification Engine (HARD: CRC/Sync; SOFT: ITA2/Language)"]
        INVARIANTS["Sanity Invariants Engine (Physical & Math Bounds)"]
    end

    subgraph Persistence ["File-Based Storage (No SQL Database)"]
        UPLOADS["data/uploads/ (Random Server UUID Files)"]
        RESULTS["data/results/case_id/ (AnalysisResult JSON)"]
        AUDIT["data/results/case_id/audit.jsonl (Append-Only Log)"]
        CONFIG["config/signetra.yaml (Tunable Thresholds & Catalogues)"]
    end

    UI_FRAME --> API_ROUTER
    SCREEN_HOME --> API_ROUTER
    SCREEN_FMT --> API_ROUTER
    SCREEN_EXPERT --> API_ROUTER
    API_ROUTER --> SEC_VALIDATOR
    API_ROUTER --> SSE_STREAM
    API_ROUTER --> PLOT_GEN

    SEC_VALIDATOR --> UPLOADS
    API_ROUTER --> INGEST
    INGEST --> DETECT --> PARAMS --> AMC --> DEMOD --> FRAME --> DEINT --> FEC --> SPLIT --> VERIFY
    VERIFY --> INVARIANTS

    INVARIANTS --> RESULTS
    INGEST --> AUDIT
    API_ROUTER --> AUDIT
    CONFIG --> API_ROUTER
    CONFIG --> DSP_Core

    class UI_FRAME,SCREEN_HOME,SCREEN_FMT,SCREEN_ANALYSE,SCREEN_SUMM,SCREEN_EVID,SCREEN_EXPERT,STATUS_CHIP client;
    class API_ROUTER,SSE_STREAM,PLOT_GEN,SEC_VALIDATOR server;
    class INGEST,DETECT,PARAMS,AMC,DEMOD,FRAME,DEINT,FEC,SPLIT,VERIFY,INVARIANTS core;
    class UPLOADS,RESULTS,AUDIT,CONFIG storage;
```

---

## 2. Execution Pipeline DAG & Partial Re-Run Model

The signal analysis pipeline is designed as an acyclic directed graph (DAG). When an analyst modifies a parameter in the **Expert Workbench** (e.g., changes the sample rate $f_s$ or overrides the modulation family to $2\text{FSK}$):

1. The changed parameter is tagged with status `ANALYST_SET`.
2. An immutable entry is appended to `audit.jsonl`.
3. Only downstream stages dependent on that parameter are invalidated and re-executed:
   - Overriding $f_s$ re-computes symbol rates, shifts, bandwidths in Hz, and re-evaluates the baud lattice.
   - Overriding Modulation re-executes Demodulation (Step 5) onward.
   - Overriding Interleaver re-executes FEC (Step 8) onward.
4. Upstream steps (file reading, spectral noise floor, CFAR detection) remain cached, ensuring sub-second re-run latency.

```mermaid
flowchart LR
    S1[1. Read File] --> S2[2. Find Signals]
    S2 --> S3[3. Measure Params]
    S3 --> S4[4. Modulation AMC]
    S4 --> S5[5. Demodulate]
    S5 --> S6[6. Find Frames]
    S6 --> S7[7. Interleaving]
    S7 --> S8[8. FEC]
    S8 --> S9[9. Header/Payload]
    S9 --> S10[10. Verify]

    style S1 fill:#141A18,stroke:#1F2724,color:#ECEFEA
    style S2 fill:#141A18,stroke:#1F2724,color:#ECEFEA
    style S3 fill:#141A18,stroke:#1F2724,color:#ECEFEA
    style S4 fill:#141A18,stroke:#1F2724,color:#ECEFEA
    style S5 fill:#0E1211,stroke:#7CE38B,stroke-width:2px,color:#7CE38B
    style S6 fill:#0E1211,stroke:#7CE38B,color:#7CE38B
    style S7 fill:#0E1211,stroke:#7CE38B,color:#7CE38B
    style S8 fill:#0E1211,stroke:#7CE38B,color:#7CE38B
    style S9 fill:#0E1211,stroke:#7CE38B,color:#7CE38B
    style S10 fill:#0E1211,stroke:#7CE38B,color:#7CE38B
```

---

## 3. Data Ingestion & Sanitization Flow

1. **Intake & Hashing:**
   - Raw bytes are streamed via chunked transfer.
   - SHA-256 hash is computed in streaming chunks before disk writing.
   - The file is saved to `data/uploads/<uuid4>.<ext>` to eliminate directory traversal risks.
   - Original filename, size, and hash are recorded in the case `audit.jsonl`.
2. **Format Sniffer:**
   - Evaluates candidate types (`cs16le`, `cu8`, `cf32le`, etc.).
   - Computes metric scores: spectral flatness, variance balance $\text{Var}(I)/\text{Var}(Q)$, clipping ratio, and size divisibility.
   - Highest-ranked format is assigned by default; user can inspect alternatives in Screen 2 (*Check Format*).
3. **Storage Model:**
   - Single-case JSON files in `data/results/<case_id>/<analysis_id>.json`.
   - Immutable append-only audit trail in `data/results/<case_id>/audit.jsonl`.
   - No external SQL/NoSQL database process required.
