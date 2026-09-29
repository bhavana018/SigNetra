---
description: Security review of code, dependencies, uploads and parsers
---

# /security-check

Report a PASS/FAIL table with evidence for each item. Fix FAILs through `/change`.

1. **Dependencies:** `pip-audit -r requirements.txt` and `npm audit --omit=dev`.
   List any high/critical issue with the fix version.
2. **Dangerous calls:** search the code for `eval(`, `exec(`, `pickle.load`,
   `allow_pickle=True`, `yaml.load(` (without `safe_load`), `shell=True`,
   `os.system`, `__import__`, `subprocess` with user input. Each must be
   absent or justified in `docs/DECISIONS.md`.
3. **Network:** confirm the server binds to `127.0.0.1`; CORS is not `*`; no
   outbound HTTP in runtime code; no CDN URLs in the built frontend.
4. **Uploads:** automated tests that (a) a filename like `../../evil.wav` is not
   used in any path; (b) files over the size limit are rejected; (c) a
   renamed text file claiming to be `.wav` is rejected; (d) disallowed
   extensions are rejected.
5. **Parser fuzzing:** feed 200 random-byte files and 50 corrupted WAV headers
   (huge sizes, zero channels, negative lengths) to every reader. Nothing may
   crash the server, hang for more than 10 s, or allocate more than the
   configured memory cap.
6. **Model file:** the loaded classifier's SHA-256 matches the pinned value;
   a tampered file is refused.
7. **Secrets and data:** no keys or tokens in the repo (`git grep -iE
   "api[_-]?key|secret|token|password"`); `data/uploads/` and large
   recordings are git-ignored.
8. **Error output:** a forced error shows a short message in the UI with no
   stack trace or server path; details go to the local log only.
9. **Report escaping:** a payload containing `<script>` and HTML tags appears
   as plain text in the UI and in the PDF.
