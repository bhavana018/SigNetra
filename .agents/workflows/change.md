---
description: Make a change safely. Impact analysis first, then approval, then change and tests
---

# /change

Use this for any change request after Phase 2, however small.

1. **Restate** the change in one or two sentences. Ask if anything is unclear.
2. **Impact analysis** (no edits yet):
   - files and functions that will change
   - tests that cover them, and new tests needed
   - effect on the result schema, API, config, UI, exports
   - rules or SPEC sections it touches; flag any conflict with
     `.agents/rules/signetra-core.md` (security, honesty, offline)
   - size: small (< 30 min) / medium / large
3. **Stop and wait** for "go".
4. Create a branch `change/<short-name>`. Make the change in small commits.
5. Update or add tests. Run `pytest -q`; run `/verify-dsp` if DSP code changed.
6. Update `docs/DECISIONS.md` if a design choice changed, `docs/LOG.md` always,
   and SPEC if behaviour changed.
7. Report: what changed (diff summary), tests run with results, anything left.
   Merge only after the user approves.

If the change turns out bigger than the analysis said, stop and re-report
instead of pressing on.
