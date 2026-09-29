# Development phases

Research → Verification → Architecture → Implementation → Testing → Demo & Polish

Each phase has an **output**, **exit criteria**, and a **gate**. At the end of
every phase the agent runs `/phase-gate` and stops. A human (Jams or the driver)
approves, the agent tags the commit `gate-N`, and only then does the next phase
begin.

Deadline: idea submission **Wed 30 Sep**. Time boxes below are agent working
time, not calendar days.

---

## Phase 1: Research (time box: 2 hours)

**Goal.** Understand the problem statement (`docs/PROBLEM_STATEMENT.md`), the
users, existing tools and the data we can get.

**Do:**
- Map every requirement in the PS to a SPEC section. List any requirement the
  SPEC does not cover.
- Note what existing tools do (GNU Radio, inspectrum, SigDigger, URH, IQEngine,
  PROCITEC go2signals) and what our design adds. One line each.
- Confirm the target users (SPEC §2 and the Impact slide): NTRO analysts first.

**Output:** `docs/RESEARCH.md`, at most 2 pages:
1. Requirements traceability table (PS requirement → SPEC section → status).
2. Gaps and open questions.
3. Decisions taken (also copied into `docs/DECISIONS.md`).

**Do not:** write code, install packages, or rewrite SPEC.

**Exit:** every PS requirement is either mapped or listed as a gap.

## Phase 1.5: Verification (time box: 2 hours)

**Goal.** Prove the plan is buildable before building it.

**Do:**
- **Libraries:** confirm each Python and npm package in SPEC installs on our
  machines (Mac and Windows), with versions pinned. Check licences are OK for
  a government tool (flag GPL/AGPL/non-commercial).
- **Data:** generate one synthetic QPSK file and one RTTY file with a
  10-line script, and read them back. Confirm the KiwiSDR route works by
  recording 30 s from a public receiver (the driver can do this by hand; see
  DATA_SOURCES §1).
- **Standards:** confirm the parameters we hard-code (ITU-R F.1487 presets,
  CCSDS sync word and code polynomials, DWD baud/shift, NAVTEX format) against
  the source documents, with the page or section quoted in `docs/DECISIONS.md`.
- **External dependencies:** confirm there are none at runtime (no API keys, no
  cloud, no CDN).

**Output:** `docs/VERIFICATION.md`: a table of each item, how it was checked,
the result (✓ / ✗ / risk), and what we change if ✗.

**Exit:** no unresolved ✗ on anything the demo depends on.

## Phase 2: Architecture (time box: 2 hours)

**Goal.** Freeze the structure so parallel work doesn't collide.

**Do:**
- Create the repo layout from SPEC §3, `git init`, `.gitignore`, pinned
  `requirements.txt` (with hashes) and `web/package-lock.json`.
- Write `sigcore/schema.py` (SPEC §4) and the stage interface: each stage takes
  the previous results and returns a `StageResult`.
- Write the API contract (SPEC §8) as an OpenAPI stub, and `config/signetra.yaml`.
- **Storage:** no database is needed. Results are JSON files, one per analysis,
  in the app data directory. (A database adds attack surface and setup work for
  no benefit here. Revisit only if we need search across many past analyses.)
- Architecture diagram in Mermaid at `docs/architecture.md`.

**Output:** runnable skeleton (health endpoint + empty UI page), schema, config,
diagram, `docs/DECISIONS.md` entries.

**Exit:** `pytest` runs (even if few tests); the server starts on 127.0.0.1
and the UI loads with networking off.

## Phase 3: Implementation (in vertical slices, tests alongside)

Build in slices that each run end to end, not layer by layer. Every function
gets its ground-truth test in the same commit. After each slice run
`/verify-dsp` (for DSP slices) and `/phase-gate`, then stop for review.

| Slice | Contents | SPEC / UI | Needed for 30 Sep? |
|---|---|---|---|
| **3A: Real-signal engine** | Intake with SHA-256 + audit log, format sniffer with scores, spectrum/params **with ±**, signal detection, FSK demod, RTTY/ITA2 decoder, SOFT verification (CONSISTENT), mode identification, provenance, JSON result, CLI. **Goal: the real DWD recording → "RTTY · 50 Bd / 450 Hz · ITA2", CONSISTENT, readable text.** | §4, 5.1–5.4, 5.6 FSK, 5.9–5.12 | **Yes** |
| **3B: App and UI v2** | FastAPI (queue, SSE, results, plots, rerun, exports JSON + PDF), React app matching `docs/ui/`: Home + queue, Check format, Analysing, Summary, Evidence, Expert (waterfall + spectrum with zoom, cursors, region select; eye diagram; lock quality; bit viewer; overrides; hypotheses; audit log) | §8–10, UI_SPEC | **Yes** |
| **3C: Classification and sample rate** | Power-law lines, cumulants, calibrated classifier, CONFLICT/UNKNOWN, blind sample-rate inference | §5.2, 5.5 | Partly (rules-based family + fs inference) |
| **3D: PSK/QAM chain with HARD verification** | PSK/QAM demod with lock metrics, block interleaver + rank test, conv K=7 Viterbi + syndrome test, framing, CRC → VERIFIED | §5.6–5.9 | Finale (BPSK + CRC if time allows) |

After the submission, for the finale: Watterson channel, NAVTEX with DX/RX
correction, RS/LDPC, other interleavers, multi-signal scenes, benchmark page.

**Jams review points:** after the 3A estimators (± values), after the 3A
decoder on the real file, after 3C features, after 3D loops.

## Phase 4: Testing & Debugging

**Goal.** Break it on purpose, fix it, prove it.

**Do:**
- Integration tests through the API for each gallery file.
- Edge cases: empty file, 1-sample file, wrong extension, huge header value,
  truncated WAV, all-zero IQ, clipped int8, pure noise, two signals in one file,
  out-of-catalogue code, wrong I/Q order.
- `/security-check` (fuzz the parsers with random bytes; upload traversal
  names like `../../x.wav`; oversized files).
- `/benchmark` and compare against SPEC §12.

**Output:** `docs/TEST_REPORT.md` with pass/fail tables, the false-VERIFIED
count, and the list of fixed bugs.

**Exit:** SPEC §12 acceptance tests pass; false-VERIFIED = 0; no open
high-severity security findings.

## Phase 5: Demo & Polish

**Do:** UI clean-up, speed (the 20 s target), README with install steps tested
on a fresh machine, `/demo-check`, `/pitch-assets`, record the 2–3 minute demo
video, offline backup of everything.

**Exit:** `/demo-check` all PASS; demo video recorded; numbers in
`docs/pitch/numbers.md` traced to benchmark output.

---

## Calendar (submission Wed 30 Sep)

| When | Phase |
|---|---|
| Tue 29, morning | 1 + 1.5 together (≈1.5 h), 2 Architecture (≈1 h). Record the real DWD file. |
| Tue 29, afternoon | 3A real-signal engine |
| Tue 29, evening–night | 3B app and UI v2 on top of 3A |
| Wed 30, morning | 3C rules-based classification + sample-rate inference (if time), 4 Testing incl. `/security-check` |
| Wed 30, afternoon | 5 Demo & Polish, demo video, `/pitch-assets`; submit |
| After 30 | 3C full, 3D, finale extras |

If time runs short, cut 3C/3D and extras, **never** verification honesty,
security, or the audit/provenance features.
