---
description: Pre-demo checklist — offline, honest, fast, and nothing fake on screen
---

# /demo-check

Work through every item. Report a PASS/FAIL table with evidence.

1. **Fresh clone:** clone the repo to a new folder, install from
   `requirements.txt` and `package-lock.json`, build the web app, start the
   server. Record every command needed; update the README if any step was
   missing.
2. **Offline:** disable networking (or block all non-localhost traffic) and run
   the full demo. Search the built frontend bundle and the Python code for
   `http://`, `https://`, `cdn`, `fonts.googleapis`, `api_key`, `openai`,
   `gemini`, `anthropic`. Anything outside docs/comments is a FAIL.
3. **No fake numbers:** grep the frontend for hard-coded numeric results,
   `illustrative`, `simulated values`, `mock`, `placeholder`, and any timer-
   driven confidence animation. Every value on screen must come from the API.
4. **Gallery:** every item loads through the normal pipeline, is tagged REAL or
   SYNTHETIC, and shows provenance. The real DWD file shows CONSISTENT with its framing numbers, and readable text.
5. **Honesty states:** load a pure-noise file → UNKNOWN. Load an out-of-catalogue
   file → not VERIFIED. Force a CONFLICT case → amber with both answers shown.
6. **Invariants:** no red invariant flags on the gallery files.
7. **Speed:** time each gallery file; flag anything over 20 s.
8. **Overrides:** change the sample rate and the modulation by hand; only
   downstream stages re-run; values show ANALYST-SET and an audit entry is written.
9. **Exports:** JSON, PDF, SigMF, bits all download and open.
10. **Screens:** screenshot each page at 1920×1080 and 1280×800; compare side by
    side with `docs/ui/*.png`; list every visible difference and fix it.
11. **Custody:** the export contains the file SHA-256, provenance and the audit
    log; "Re-run identically" gives the same result.

Fix every FAIL, then run the list again.
