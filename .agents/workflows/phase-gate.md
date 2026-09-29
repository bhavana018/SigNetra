---
description: End-of-phase review. Checks exit criteria, summarises, and stops for approval
---

# /phase-gate

1. Name the phase that is ending (see `docs/PHASES.md`).
2. Check each exit criterion for that phase. Table: criterion · evidence
   (file, test, command output) · PASS/FAIL.
3. Run `pytest -q` and, from Phase 3 onward, `/verify-dsp`. Include results.
4. List: what was done, what was cut or deferred (and why), open risks, and
   decisions added to `docs/DECISIONS.md`.
5. Explain the phase in 5–8 plain-English lines for a non-DSP reader.
6. List anything Jams should check (maths, thresholds, assumptions).
7. Commit everything. Propose the tag `gate-N` but **do not create it** until
   the user replies "approved".
8. Stop. Do not begin the next phase.
