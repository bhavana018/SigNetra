# SigNetra: prompts to build the working prototype

Paste these into Antigravity **one at a time, in order**. After each phase the
agent stops with a gate report. Read the "check before approving" list under
that prompt, then reply `approved` (or ask for fixes).

---

## 0. Set up the new project (10 minutes, no agent yet)

1. Rename the old folder to `SigNetra_attempt1` and keep it. Don't delete it.
2. Make a new empty folder called **`SigNetra`**.
3. Unzip this pack and copy its **contents** (not the `signetra-pack` folder
   itself) into `SigNetra`. On a Mac, press Cmd + Shift + . in Finder to
   check the hidden `.agents` folder came across.
4. Paste the official problem statement text into
   `SigNetra/docs/PROBLEM_STATEMENT.md`.
5. Open `SigNetra` in Antigravity (File → Open Folder) and start a **new**
   agent conversation.
6. Antigravity settings: agent mode **agent-assisted / review-driven**;
   terminal auto-execution **off** (it asks before each command; read, then
   approve).
7. Type `/` in the agent chat. You should see `/phase-gate`, `/change`,
   `/security-check`, `/verify-dsp` and the others.
8. Open `docs/ui/1-home.html` in your browser once, so you know what you're
   building.

---

## 1. RESTART: paste first

```
You are the lead engineer on SigNetra, Team GEN63's working prototype for
Smart India Hackathon 2026, problem statement SIH26147 (NTRO): automated
analysis of .IQ and .wav radio recordings with signal parameter extraction.
This is a fresh start in a new folder; ignore any earlier attempt.

Read completely, in this order, before doing anything:
1. AGENTS.md
2. .agents/rules/signetra-core.md (always on; overrides your defaults)
3. docs/PROBLEM_STATEMENT.md (source of truth for requirements)
4. docs/PHASES.md (phases, gates, slices and the calendar)
5. docs/SPEC.md (what to build: pipeline, schema, API)
6. docs/UI_SPEC.md and open every file in docs/ui/ (the approved design;
   match it closely; all values in it are examples, never copy them)
7. docs/DATA_SOURCES.md (data and tools; there are no API keys)

The product in one line: an offline analyst workbench that reads an unknown
recording, finds each signal, measures it with ± uncertainty, identifies the
mode, demodulates and decodes it, and states exactly how the answer was
checked: VERIFIED (hard check such as a CRC), CONSISTENT (soft check),
ESTIMATED, CONFLICT, ANALYST-SET, UNKNOWN or UNAVAILABLE. Every file is
hashed on intake, every action goes into an append-only audit log, and every
result can be re-run identically.

Deadline: idea submission Wed 30 Sep. The calendar in docs/PHASES.md says
what must work by then (slices 3A and 3B) and what waits for the finale.

How we work:
- One phase or slice at a time. End each with /phase-gate and STOP. Never
  start the next one until I reply "approved". Tag the commit gate-N then.
- Tests are written with the code, against synthetic signals with known
  answers.
- After Phase 2, every change I ask for goes through /change.
- Security rules are not optional. Ask before any new package, and before
  any command that deletes data or touches anything outside this folder.
- Never show a number that isn't computed from the input. Never mark
  anything VERIFIED without a passing HARD check. Never create a file and
  call it REAL.
- I'm not a signal-processing expert. After each step, explain in 5–8 plain
  lines what it does, how we know it works (which test, which number), and
  what could still be wrong.

First task now, no code:
1. Summarise in 10 bullets or fewer: the phases and slices, what must work
   by 30 Sep, the status tiers, the security rules, and the UI screens.
2. List anything unclear or risky for the deadline, with your suggested fix.
Then wait for my next prompt.
```

---

## 2. Phase 1 + 1.5: research and verification (≈1.5 hours)

```
Do Phase 1 and Phase 1.5 together (docs/PHASES.md), time box 1.5 hours.
Produce:
- docs/RESEARCH.md (max 2 pages): a table mapping every requirement in
  docs/PROBLEM_STATEMENT.md to a SPEC section (covered / partly / gap), one
  line each on existing tools (GNU Radio, inspectrum, SigDigger, URH,
  IQEngine, PROCITEC go2signals) and what we add, and open questions.
- docs/VERIFICATION.md: a table (item · how checked · result · action) for
  each Python and npm package (installs on Mac and Windows, pinned version,
  licence OK for a government tool), a tiny script that writes and reads
  back one synthetic 50 Bd / 450 Hz RTTY file, the standard values we
  hard-code (DWD RTTY baud/shift, ITA2 framing, CCSDS sync word, K=7
  polynomials) checked against their sources, and confirmation that nothing
  needs network, keys or cloud at runtime.
Ask before installing anything. Record decisions in docs/DECISIONS.md.
Finish with /phase-gate and stop.
```

**Check before approving:** every PS requirement appears in the table; no
package is flagged GPL/AGPL or non-commercial without a replacement; nothing
needs the internet at runtime.

**Meanwhile (Jams):** record the real DWD RTTY file with KiwiSDR
(`docs/DATA_SOURCES.md` §1). Without it, the "real signal" claim can't be made.

---

## 3. Phase 2: architecture (≈1 hour)

```
Start Phase 2. Build the skeleton as docs/PHASES.md Phase 2 says: the repo
layout from SPEC §3, git init with the provided .gitignore, pinned
requirements (with hashes) and web lockfile, sigcore/schema.py exactly as
SPEC §4 (Param with uncertainty, Verification with tier, SignalResult with
mode and hypotheses, Provenance), the stage interface, the audit-log writer
(append-only JSON Lines), config/signetra.yaml (thresholds, catalogues,
mode profiles, classification marking, upload limits, model hash), the
FastAPI app bound to 127.0.0.1 with /api/health and /api/system, and a
React + Vite + TypeScript app with the design tokens from UI_SPEC §1, the
fonts bundled via @fontsource, the StatusChip component (UI_SPEC §2), and
the app frame (classification banners + header) rendering an empty Home.
No database: results are JSON files. Security from the start: strict CORS,
upload size/type limits, random server-side file names, safe YAML loading.
It must run with networking off. Finish with /phase-gate and stop.
```

**Check before approving:** the empty app opens at 127.0.0.1 and looks like
the top of `docs/ui/1-home.png` (banners, header, colours, fonts); turn Wi-Fi
off and reload, and it still works; `git log` shows commits.

---

## 4. Slice 3A: real-signal engine (the core)

```
Start slice 3A (docs/PHASES.md). Tests with every function.
Build in sigcore: intake (SHA-256 before anything else, audit entry),
format sniffer with scored candidates (SPEC §5.1), detection of every
signal (§5.3), parameter estimation with ± uncertainty and n (§5.4, §5.12),
the FSK demodulator (§5.6), the RTTY/ITA2 decoder with its SOFT check
(§5.10: start/stop framing ratio + readable-text ratio using a word list
independent of the synthetic test text), mode identification from the
config profiles (§5.11), the hypotheses list, provenance, invariants, and
`python cli.py analyze <file> --json out.json`.
Test on synthetic RTTY (50 Bd / 450 Hz and 45.45 Bd / 170 Hz, with noise and
a frequency offset). Then run the real DWD file I add with /add-real-signal.
It must give mode "RTTY · 50 Bd / 450 Hz · ITA2", status CONSISTENT with
the framing numbers, and readable text. If the real file fails, show me the
tone histogram and framing statistics before changing any threshold.
Run /verify-dsp, then /phase-gate, and stop.
```

**Check before approving:**
- Synthetic RTTY decodes to the exact text it was generated with.
- Every number in `out.json` has a ± and a method.
- The real file's status is **CONSISTENT, not VERIFIED**, and the text reads
  like a weather bulletin.
- Pure noise gives UNKNOWN.
- The sample rate is never VERIFIED.
- Send Jams the ± method note and the framing numbers.

---

## 5. Slice 3B: app and UI v2

```
Start slice 3B. Build the server API from SPEC §8 (upload one or many,
queue with one worker, SSE events with key numbers and log lines, results,
plots downsampled server-side, rerun from step with overrides, region
analysis, history, audit, system, exports JSON + PDF + SigMF), then the
React screens exactly as docs/UI_SPEC.md and docs/ui/*.html:
Home with intake options, drop zone (200px) and work queue; Check format
(only when no header, with scores and sample-rate candidates); Analysing
(progress, 10 steps with key numbers, waterfall with boxes, live run log);
Result Summary (signal tabs, mode banner with the verification tier and
its numbers, 10 fact cards with ± and status, decoded payload, provenance
strip, Re-run identically); Evidence (table with method and basis, side
panel with 95% interval, plot, calculation, candidates); Expert (pipeline
rail, toolbar with zoom, pan, cursors A/B with Δf/Δt readout, region select
and Analyse selection, waterfall, spectrum, eye diagram, lock quality, frame
layout, bit viewer, overrides with re-run, hypotheses, audit log).
Plots with the bundled plotly.js-dist-min. Every value from the API; nothing
hard-coded. Take screenshots of each screen at 1280×800 and compare them
with docs/ui/*.png; list the differences and fix them.
Finish with /phase-gate and stop.
```

**Check before approving:**
- Put each of your screenshots next to the matching `docs/ui/*.png`. Same
  layout and look?
- Drop the real DWD file: queue → Analysing → Summary works end to end.
- Change the sample rate in Expert: only later steps re-run, the value shows
  ANALYST-SET, and the audit log gets an entry.
- The PDF export contains the hash and the audit log.
- Browser dev tools → Network: only `127.0.0.1` requests.

---

## 6. Slice 3C: classification and sample rate (Wed morning, if time)

```
Start slice 3C. Implement the rule-based evidence of SPEC §5.5 (envelope,
FSK histogram, power-law lines x/x²/x⁴/x⁸, cumulants) giving a family with
evidence, CONFLICT and UNKNOWN handling, and blind sample-rate inference
(§5.2) with the bandwidth plausibility check. The trained classifier is
optional today; if you add it, pin its SHA-256 in config, calibrate it,
and label it "synthetic-trained; not validated on real HF".
Test on the header-stripped copy of the real DWD file: report where 12 kHz
(or the true rate) ranks. Run /verify-dsp, then /phase-gate, and stop.
```

**Check before approving:** the true sample rate is in the top 3 for the
stripped real file; QPSK vs 8PSK is separated by the power-law lines on
synthetic files; a noise file gives UNKNOWN, not a guess.

---

## 7. Phase 4: testing and debugging (Wed morning)

```
Start Phase 4 (docs/PHASES.md). Integration tests through the API for every
sample; the edge cases listed in PHASES.md; /security-check; false-VERIFIED
count on noise and out-of-catalogue files (must be 0). Fix failures through
/change. Write docs/TEST_REPORT.md. Finish with /phase-gate and stop.
```

**Check before approving:** false-VERIFIED = 0; no high or critical findings
in `/security-check`; the edge-case table is all PASS or explained.

---

## 8. Phase 5: demo and polish (Wed afternoon)

```
Start Phase 5. Run /demo-check until everything passes, then /pitch-assets.
Write a 2–3 minute demo script that starts with dropping the real DWD file
and ends on the Expert screen showing cursors and the audit log. Update
README with install steps tested on a fresh clone. Finish with /phase-gate.
```

**Check before approving:** a teammate can install and run it from the
README alone; the demo video is recorded and saved offline.

---

## Everyday helpers

**Change something:** `/change` followed by what you want, e.g.
`/change make the waterfall taller on the Expert screen`

**Explain it to me:**
```
Explain what you just built in plain English for someone new to radio: what
it does, input and output, an everyday analogy, how we know it works (which
test, which number), and what a DSP expert should double-check.
```

**Something looks wrong:**
```
Don't change code yet. Reproduce it with a synthetic file whose answer we
know, show the numbers for each stage, and tell me the first stage where the
value departs from the known answer. Then propose a fix through /change.
```

**The agent is cutting a corner:**
```
Check this against .agents/rules/signetra-core.md. If it would show a number
not computed from the input, weaken a test or a security rule, add a network
call, or mark something VERIFIED without a HARD check, don't do it. Propose
an honest alternative.
```

**The UI drifted from the design:**
```
Compare this screen with docs/ui/<file>.png and docs/UI_SPEC.md. List every
difference in layout, spacing, colour, font and wording, then fix them
through /change.
```
