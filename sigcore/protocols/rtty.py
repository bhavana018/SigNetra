"""RTTY (async 2FSK + ITA2) demodulation and decoding for real recordings.

Pipeline for one signal:
  1. Mix the signal centre to 0 Hz and apply a channel low-pass filter.
  2. FM discriminator, normalised so mark/space sit near +1/-1.
  3. Asynchronous (UART-style) character sync: every character is re-timed
     on its own start-bit edge, so small baud/sample-rate errors and the
     1.5-bit stop element do not accumulate.
  4. ITA2 with LTRS/FIGS shifts.
  5. SOFT check (RTTY carries no CRC): stop-bit framing ratio plus a
     printable-character ratio. A dictionary word-hit ratio is reported as
     supporting evidence only (never used to pass).

Both mark/space polarities are tried; the one with the better framing ratio
is reported.
"""
from __future__ import annotations

import numpy as np
from scipy.signal import firwin, fftconvolve

ITA2_LTRS = {
    0x03: 'A', 0x19: 'B', 0x0E: 'C', 0x09: 'D', 0x01: 'E', 0x0D: 'F',
    0x1A: 'G', 0x14: 'H', 0x06: 'I', 0x0B: 'J', 0x0F: 'K', 0x12: 'L',
    0x1C: 'M', 0x0C: 'N', 0x18: 'O', 0x16: 'P', 0x17: 'Q', 0x0A: 'R',
    0x05: 'S', 0x10: 'T', 0x07: 'U', 0x1E: 'V', 0x13: 'W', 0x1D: 'X',
    0x15: 'Y', 0x11: 'Z',
}
# ITA2 figures (ITU-T S.1). Codes left unassigned by ITA2 decode to '?'.
ITA2_FIGS = {
    0x03: '-', 0x19: '?', 0x0E: ':', 0x09: '?', 0x01: '3', 0x0D: '?',
    0x1A: '?', 0x14: '?', 0x06: '8', 0x0B: '?', 0x0F: '(', 0x12: ')',
    0x1C: '.', 0x0C: ',', 0x18: '9', 0x16: '0', 0x17: '1', 0x0A: '4',
    0x05: "'", 0x10: '5', 0x07: '7', 0x1E: '=', 0x13: '2', 0x1D: '/',
    0x15: '6', 0x11: '+',
}
SPACE, CR, LF, LTRS, FIGS, NUL = 0x04, 0x08, 0x02, 0x1F, 0x1B, 0x00

# Independent of any synthetic test text: common English and German words
# found in marine weather bulletins and general text.
WORDLIST = {
    "THE", "AND", "FOR", "WITH", "FROM", "THIS", "THAT", "ARE", "WAS", "NOT",
    "WIND", "WINDS", "SEA", "SEAS", "NORTH", "SOUTH", "EAST", "WEST", "GALE",
    "WARNING", "WEATHER", "FORECAST", "HIGH", "LOW", "PRESSURE", "MOVING",
    "SLOWLY", "RAIN", "FOG", "VISIBILITY", "GOOD", "MODERATE", "POOR",
    "DEUTSCHER", "WETTERDIENST", "DWD", "UTC", "UHR", "UND", "DER", "DIE",
    "DAS", "WIND", "NORD", "SUED", "OST", "WEST", "SEEGANG", "SICHT",
    "DEUTSCHE", "BUCHT", "OSTSEE", "NORDSEE", "WARNNACHRICHT", "HAMBURG",
    "RESTRICTED", "MANOEUVRABILITY", "VESSEL", "POSITION", "NAVIGATION",
    "BETWEEN", "AREA", "TIME", "DATE", "ISSUED", "VALID", "UNTIL",
}


def _channelise(iq: np.ndarray, fs: float, center: float, shift: float, baud: float) -> np.ndarray:
    n = np.arange(len(iq))
    bb = iq * np.exp(-2j * np.pi * center * n / fs)
    cutoff = min(shift / 2 + 1.2 * baud, 0.45 * fs)
    taps = int(4 * fs / baud) | 1
    h = firwin(taps, cutoff, fs=fs)
    return fftconvolve(bb, h, mode="same")


def discriminate(iq: np.ndarray, fs: float, center: float, shift: float, baud: float) -> np.ndarray:
    """Normalised discriminator output: about +1 on the upper tone, -1 on the lower."""
    bb = _channelise(iq, fs, center, shift, baud)
    f = np.angle(bb[1:] * np.conj(bb[:-1])) * fs / (2 * np.pi)
    return np.concatenate([[0.0], f / (shift / 2)])


def _ita2_text(codes: list[int]) -> str:
    out, figs = [], False
    for c in codes:
        if c == LTRS:
            figs = False
        elif c == FIGS:
            figs = True
        elif c == SPACE:
            out.append(' ')
        elif c == CR:
            out.append('\r')
        elif c == LF:
            out.append('\n')
        elif c == NUL:
            continue
        else:
            out.append((ITA2_FIGS if figs else ITA2_LTRS).get(c, '?'))
    return ''.join(out)


def _uart(d: np.ndarray, sps: float, upper_is_mark: bool):
    m = d if upper_is_mark else -d          # >0 means mark
    mark = m > 0
    N = len(m)
    q = max(1, int(round(0.2 * sps)))

    def level(center: float) -> float:
        c = int(round(center))
        return float(np.mean(m[max(0, c - q): min(N, c + q + 1)]))

    codes, total, valid = [], 0, 0
    i = 1
    last = N - int(6.5 * sps) - q - 1
    while i < last:
        if mark[i - 1] and not mark[i]:
            if level(i + 0.5 * sps) >= 0:       # false start
                i += 1
                continue
            code = 0
            for k in range(5):
                if level(i + (1.5 + k) * sps) > 0:
                    code |= 1 << k
            stop_ok = level(i + 6.5 * sps) > 0
            total += 1
            if stop_ok:
                valid += 1
                codes.append(code)
                i = int(i + 7.0 * sps)
            else:
                i = int(i + 1.0 * sps)
        else:
            i += 1
    return codes, total, valid


def decode_rtty(iq: np.ndarray, fs: float, baud: float, shift: float, center: float = 0.0) -> dict:
    d = discriminate(iq, fs, center, shift, baud)
    sps = fs / baud
    best = None
    for upper_is_mark in (True, False):
        codes, total, valid = _uart(d, sps, upper_is_mark)
        text = _ita2_text(codes)
        framing = valid / total if total else 0.0
        printable = [c for c in text if c not in '\r\n']
        ok_chars = sum(1 for c in printable if c.isalnum() or c in " .,-/()+=:'")
        printable_ratio = ok_chars / len(printable) if printable else 0.0
        words = [w for w in ''.join(c if c.isalpha() else ' ' for c in text).split() if len(w) >= 3]
        word_hits = sum(1 for w in words if w in WORDLIST)
        cand = {
            "upper_tone_is_mark": upper_is_mark,
            "framing_ratio": framing,
            "frames_total": total,
            "frames_valid": valid,
            "printable_ratio": printable_ratio,
            "word_hits": word_hits,
            "words_checked": len(words),
            "text": text,
        }
        if best is None or (framing, printable_ratio) > (best["framing_ratio"], best["printable_ratio"]):
            best = cand
    best["passed"] = best["frames_total"] >= 10 and best["framing_ratio"] >= 0.85 and best["printable_ratio"] >= 0.5
    return best
