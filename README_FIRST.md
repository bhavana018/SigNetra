# Start here (for the teammate driving Antigravity)

You're building the live demo for **SIH26147 (NTRO)**. You don't need radio or
signal-processing knowledge to drive the agent; the rules and spec carry that.
Your job: run the prompts in order, keep the agent honest, and ask Jams when a
maths question comes up.

## Setup

1. Make a new empty folder called `SigNetra`, copy this pack's contents into
   it (including the hidden `.agents/` folder), and open it in Antigravity.
   Follow `docs/KICKOFF_PROMPTS.md` section 0 step by step.
2. Check that Antigravity lists the rule `signetra-core` and that typing `/`
   shows `/phase-gate`, `/change`, `/security-check`, `/verify-dsp`,
   `/benchmark`, `/add-real-signal`, `/demo-check`, `/pitch-assets`.
3. Put the official problem statement text in `docs/PROBLEM_STATEMENT.md`.
4. Open `docs/KICKOFF_PROMPTS.md` and follow it from "Before you start".

## What makes our demo different (tell the agent to protect these)

1. It says **exactly how each answer was checked**: VERIFIED (hard check such
   as a CRC) or CONSISTENT (soft check), never faked: false-VERIFIED stays 0.
2. It decodes **real** HF signals to readable text (German Weather Service
   RTTY), not only synthetic files.
3. It works out the **sample rate and file format** when the metadata is
   missing.
4. It says **UNKNOWN** or **CONFLICT** instead of guessing.
5. It runs **fully offline**, which is how NTRO would actually use it.

## The design

The approved screens are in `docs/ui/` (open the `.html` files in a browser,
or look at the `.png` files). `docs/UI_SPEC.md` explains them. The app must
look like these.

## Timeline

See `docs/PHASES.md`. In short:

| When | Phase |
|---|---|
| Tue 29 morning | 1 + 1.5, 2; record the real DWD file |
| Tue 29 afternoon | 3A real-signal engine |
| Tue 29 night | 3B app and UI v2 |
| Wed 30 morning | 3C (if time), 4 Testing |
| Wed 30 afternoon | 5 Demo & Polish; submit |

To change anything later, use `/change`. It shows you the impact before
touching code, so edits stay safe and quick.

## Red flags — stop the agent if you see any

- A number on screen that doesn't come from the backend.
- The words "illustrative", "mock", "simulated values" in the UI.
- A test being deleted or loosened to go green.
- Any `https://` request in the browser's network tab.
- VERIFIED appearing on a pure-noise file.
