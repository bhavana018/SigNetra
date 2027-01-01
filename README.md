# SigNetra

SigNetra takes an unknown radio recording, measures how it was transmitted, and decodes it where it can. Every measurement comes with an uncertainty, and every decode says how it was checked.

The name comes from "netra", which means "eye".

**Status:** working prototype. It currently handles one signal family, RTTY (2-tone FSK), from start to finish.

## Result on a real signal

The test recording is two minutes of a German Weather Service (DWD) broadcast on 10100.8 kHz, captured on 29 September 2026 through a public KiwiSDR receiver near Hamburg.

| Measurement | Result |
|---|---|
| Symbol rate | 50.000 ± 0.002 Bd |
| Frequency shift | 450.04 ± 0.07 Hz |
| In-band SNR | 25.6 ± 0.3 dB |
| Characters with a valid stop bit | 776 of 820 (94.6%) |
| Identified mode | RTTY, 50 Bd / 450 Hz, ITA2 |
| Check | CONSISTENT |

The decoded text is readable navigational warnings for the German Bight, with some character errors.

The result is CONSISTENT, not VERIFIED, because RTTY has no checksum. The framing and text look right, but nothing in the signal can prove that every character is correct.

## How it works

1. **Intake:** hash the file (SHA-256) and read the recording.
2. **Find the signal:** locate the strongest pair of tones in the spectrum.
3. **Measure:** estimate symbol rate, shift and SNR, each with an uncertainty.
4. **Demodulate:** turn the changing frequency into bits, re-syncing on each character's start bit.
5. **Decode:** convert the bits to text with the ITA2 (Baudot) code.
6. **Check:** test the framing and the text, then report how far the result can be trusted.

## Run it

Developed on macOS (Apple Silicon) with Python 3.14. You also need Node.js.

**Backend**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn server.app:app --host 127.0.0.1 --port 8000
```

**Frontend**, in a second terminal

```bash
cd web
npm install
npm run dev
```

Then open http://127.0.0.1:5173.

**Command line**

```bash
python cli.py analyze recording.wav --json result.json
```

**Tests**

```bash
pip install httpx
python -m pytest -q
```

The DWD recording isn't in this repo because of its size. Its source details and SHA-256 are in `data/gallery/real/dwd_10100k8_iq.json`.

## Limitations

- It decodes RTTY only. Other modulations, error-correction decoding and de-interleaving are planned in `docs/SPEC.md` but not built.
- It analyses the single strongest signal in a recording.
- Only WAV files are read properly so far.
- The measured shift can be about 1% off when the symbol rate is close to half the shift.
- It has been tested on synthetic signals and one real recording.

## Project layout

| Folder | Contents |
|---|---|
| `sigcore/` | Signal analysis engine (Python, NumPy, SciPy) |
| `server/` | Local API (FastAPI) |
| `web/` | Interface (React, TypeScript) |
| `tests/` | Automated tests |
| `docs/` | Specification, design decisions and UI mockups |

## Credits and use of AI

This is a solo project by Bhavana Chandra, an ECE student at SRM University AP.

I captured the off-air recording, chose the interface design and directed the build. Most of the code and the specification were written with AI tools (Google Antigravity and Claude).
