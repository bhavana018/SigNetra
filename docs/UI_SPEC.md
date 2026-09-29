# SigNetra UI specification (approved v2 design)

The approved screens are in `docs/ui/`:

| File | Screen |
|---|---|
| `1-home.html` / `.png` | Home: intake, work queue, samples, recent analyses |
| `2-check-format.html` / `.png` | Check format (only when a file has no header) |
| `3-analysing.html` / `.png` | Live analysis progress and run log |
| `4a-summary.html` / `.png` | Result, Summary level |
| `4b-evidence.html` / `.png` | Result, Evidence level |
| `4c-expert.html` / `.png` | Result, Expert workbench |

**Match these closely:** layout, spacing, colours, type, copy tone. The HTML
files are the source of truth for styling (open them in a browser; the links
between them work). The PNGs are for quick viewing. Fonts in the PNGs fell
back to a system font; the real app uses the fonts below.

**Everything shown in the mockups is an example.** File names, numbers and
text in square brackets are placeholders. In the app, every value comes from
the backend result (rules §2). Never copy a mockup number into the UI.

---

## 1. Design tokens

Put these in one place (`web/src/theme.ts` or CSS variables) and use them
everywhere.

| Token | Value | Use |
|---|---|---|
| `bg` | `#07090A` | page background |
| `panel` | `#0E1211` | cards and panels |
| `panel2` | `#141A18` | inputs, inner areas |
| `plotBg` | `#0A0D0C` | plot backgrounds |
| `border` | `#1F2724` | panel borders, row lines |
| `border2` | `#2C3632` | buttons, inputs |
| `text` | `#ECEFEA` | main text |
| `muted` | `#8C958F` | secondary text |
| `accent` | `#7CE38B` | brand accent: primary buttons, active items, signal traces |
| `accentSoft` | accent at 14% alpha | active tab / selected row fill |
| `verified` | `#6FE08A` | VERIFIED / CONSISTENT |
| `estimated` | `#7AA7FF` | ESTIMATED |
| `conflict` | `#F2B75C` | CONFLICT, secondary signal boxes |
| `unknown` | `#9AA39D` | UNKNOWN / UNAVAILABLE |
| `bad` | `#FF7A6B` | failed hypothesis, invariant violation |
| `bandUnclass` | `#15291B` | classification banner (UNCLASSIFIED) |
| `bandRestricted` | `#3D3210` | banner (RESTRICTED) |
| `bandConfidential` | `#3D1818` | banner (CONFIDENTIAL) |

- **Fonts:** Space Grotesk (UI text, headings) and JetBrains Mono (all
  numbers, hashes, labels, chips). **Bundle them with `@fontsource/space-grotesk`
  and `@fontsource/jetbrains-mono`.** No Google Fonts link in the app, because
  it must run offline. (The mockups use Google Fonts only for preview.)
- **Radii:** panels 14px (12px in Expert), inputs 8px, buttons and segmented
  controls fully rounded (999px), chips 6px.
- **Eyebrow labels:** JetBrains Mono, 11px, uppercase, letter-spacing 0.12em,
  muted.
- **Glow:** only on the primary button, the progress bar and the drop-zone
  icon (`box-shadow: 0 0 0 1px accent@40%, 0 0 36px accent@33%`). Nowhere else.
- **Accent is configurable** in settings (default green; alternatives
  `#5EE6C0`, `#A55BFF`, `#E8E8E3`). Status colours are *not* configurable.

## 2. Status chips (the most important component)

One component, `StatusChip`, is used everywhere a status appears. Always text
plus colour, never colour alone.

| Status | Look | Meaning | When allowed |
|---|---|---|---|
| `VERIFIED · <check>` | solid green tint, e.g. `VERIFIED · CRC-16` | hard check passed | CRC match, sync word over ≥3 frames, re-encode BER below threshold |
| `CONSISTENT` | green text, **dashed** green outline | soft check passed | e.g. ITA2 framing ≥ 90% plus text plausibility; never for a hard proof |
| `ESTIMATED` | blue tint | measured, with ± | any measured value |
| `CONFLICT` | amber tint | methods disagree | rule evidence ≠ classifier, etc. |
| `ANALYST-SET` | white text, grey outline | a person entered it | overrides, confirmed sample rate |
| `UNKNOWN` | grey tint | outside the catalogue / insufficient evidence | |
| `UNAVAILABLE` | grey tint | cannot exist in this data | e.g. RF centre in a baseband file |

## 3. App frame (every screen)

- **Classification banner**, 22px, top *and* bottom, centred mono text.
  Default `UNCLASSIFIED · DEMO DATA`; configurable (`UNCLASSIFIED`,
  `RESTRICTED`, `CONFIDENTIAL`) in config, with the matching band colour.
- **Header**, 64px: logo mark (4 white squares in a plus, centre square in
  accent), wordmark "SigNetra" (26px, 600), then:
  - on Home: nav (Analyse, Queue n, History, Accuracy, Scope & limits,
    Audit log) and, on the right, `CASE [id]` and `ANALYST [name]`;
  - on result screens: file name and case, a centred segmented control
    **Summary | Evidence | Expert**, and `Export ▾` on the right.

## 4. Screens

### 4.1 Home (`1-home`)
- Title block: "SigNetra" 44px plus a one-line tagline; on the right, system
  chips: `OFFLINE · 127.0.0.1`, `ENGINE <version>`, `MODEL HASH ✓` (or a red
  chip if the check fails), `CATALOGUE <n mods · n interleavers · n codes>`.
- **Drop zone: 200px tall** (as drawn), dashed border, dot texture, glowing
  icon tile. Accepts one or many files and a "browse files" link.
- Intake options: Case ID, Analyst, "Detect and analyse every signal",
  "Parameters only". Note: "Every file is hashed (SHA-256) on intake. The
  original is never modified."
- **Work queue:** files processed one at a time in the background; each row
  shows state (RUNNING with step and a thin progress bar, WAITING, or a final
  StatusChip). Clicking opens the analysis or result.
- Reference samples: 4 cards tagged `● REAL · OFF-AIR` or `○ SYNTHETIC`,
  real ones showing frequency, date and receiver from the provenance JSON.
- Recent analyses table at the bottom: File, SHA-256 (short), Case, Mode,
  Result (StatusChip), When.

### 4.2 Check format (`2-check-format`), only when there's no usable header
- File strip: name, size, SHA-256, header found or not, filename hints.
- Three best format readings as cards: format name, **score**, spectrum
  preview, and the scoring numbers (floor flatness, I/Q balance, clipping or
  NaN share). Best one pre-selected with accent border.
- Sample-rate candidates table: rate, implied baud and shift, bandwidth
  plausibility check, fit score, plus a "known sample rate" input. Note that it
  stays ESTIMATED unless typed in or read from a header.
- Note on I/Q swap: resolved at decode time.
- The analyst's choice is written to the audit log.

### 4.3 Analysing (`3-analysing`)
- Progress panel: step x of 10, which signal, elapsed time, glowing bar.
- Step list (10 steps) with each finished step's **key numbers with ±** and
  its time; the current step highlighted; later steps dimmed.
- Waterfall with every detected signal boxed (current signal in accent,
  others amber).
- **Run log** (mono, timestamps) streamed from the backend over SSE.
- Buttons: Cancel, Run in background (moves to queue), View result.

### 4.4 Result: Summary (`4a-summary`)
- **Signal selector:** one tab per detected signal with its short mode and
  StatusChip.
- **Mode identification banner:** big mode line (e.g. "RTTY · 50 Bd / 450 Hz ·
  ITA2") plus the matched profile; on the right, the verification tier with
  **the exact check and its numbers**, and why it can or can't reach VERIFIED.
- **10 fact cards:** Modulation, Symbol rate, Shift (FSK) or Roll-off
  (PSK/QAM), SNR, Carrier offset (+ drift), Bandwidth 99% (+ −3 dB), Sample
  rate, Active time, Interleaving, Error coding. Each shows value **± uncertainty**,
  a plain-word subtitle, and a StatusChip. Technical term first.
- Decoded payload with header and payload coloured; Copy.
- **Provenance strip:** file SHA-256, engine version, model hash, analyst,
  overrides count, RF centre availability, and **Re-run identically**.

### 4.5 Result: Evidence (`4b-evidence`)
- Table: Parameter · Value ± · Status · Method · Basis (sample size, agreement
  between methods, caveats such as "synthetic-trained; not validated on real
  HF").
- Selecting a row opens the side panel: value with 95% interval, method in one
  paragraph, the supporting plot, the calculation in mono, rejected candidates,
  "why not verified", and buttons Override / Open in Expert.
- Legend of all statuses at the bottom.

### 4.6 Result: Expert (`4c-expert`)
- Left: pipeline steps with timings, and engine version and config hash.
- **Toolbar:** Zoom, Pan, Cursors A/B, Select region, Reset; a live readout
  (`A→B Δf … Hz Δt … ms ⇒ … Bd`); **Analyse selection** re-runs the pipeline
  on the selected time–frequency region only.
- Large waterfall with signal boxes, cursors and selection.
- Four smaller plots: Spectrum (with cursors and −3 dB / 99% marks), **Eye
  diagram**, **Lock quality over time**, Frame layout (constant columns =
  header). For PSK/QAM the eye panel can switch to the constellation, shown
  **only when locked**.
- Bit viewer: bin / hex / decoded, header and payload coloured, one frame per
  line.
- Right: Overrides (any parameter; "Re-run from step n"; changed values become
  ANALYST-SET), Hypotheses tried (each with its test statistic and pass/fail,
  and how many were pruned), **Audit log** (append-only, included in every
  export).

## 5. Behaviour

- Every value on screen comes from the API result; no hard-coded numbers.
- Plots are interactive (Plotly with the bundled `plotly.js-dist-min`):
  zoom/pan, shared cursors, box select. Large data is downsampled server-side.
- Long work streams progress over SSE; the UI never blocks.
- Export menu: PDF report, JSON result, SigMF annotations, **isolated signal
  as SigMF IQ**, bits, demodulated audio (analog only). Every export includes
  file hash, engine version, config hash, analyst and the audit log.
- Keyboard: `1/2/3` switch Summary / Evidence / Expert; `A`/`B` place cursors;
  `Esc` clears the selection.
- Accessibility: text contrast ≥ 4.5:1; status is never colour alone; all
  controls are real buttons/inputs with labels.
