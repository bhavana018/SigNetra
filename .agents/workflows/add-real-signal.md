---
description: Add a real off-air recording to the gallery with provenance, and test it
---

# /add-real-signal

Ask me for anything below you don't know. Never invent provenance.

1. Get the file path and move it into `data/gallery/real/`.
2. Create `<name>.provenance.json`:
   ```json
   {
     "label": "REAL (off-air)",
     "signal": "DWD RTTY Programme 1",
     "receiver": "<KiwiSDR host + location>",
     "centre_freq_khz": 10100.8,
     "mode": "iq",
     "utc_start": "2026-09-27T09:12:00Z",
     "duration_s": 120,
     "sample_rate_hz": "<from WAV header>",
     "expected": "2FSK, 50 baud, 450 Hz shift, ITA2 text",
     "recorded_by": "<name>",
     "notes": ""
   }
   ```
   The `expected` field is what public schedules say, **not** ground truth; the
   UI must not show it as truth. It is only used to check our result by hand.
3. Read the WAV header and confirm the sample rate and channel count.
4. Run the full pipeline. Report: detected signals (boxes), parameters with
   sources, modulation status, verification result, first 300 characters of
   decoded text.
5. Also write a header-stripped raw copy (`cs16le`, no filename hint) into
   `data/gallery/real/stripped/` and run it, to test the sniffer and blind
   sample-rate inference. Report where the true rate ranks.
6. If decoding fails, don't tune thresholds to this one file. Show the FSK
   histogram, tone estimates, baud estimate and framing statistics, and ask Jams.
7. Add a gallery card entry and a line to `docs/LOG.md`.
