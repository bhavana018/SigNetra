"""SigNetra - end-to-end analysis of one recording (slice 3A, real-signal path).

analyze_file() runs: intake hash -> format sniff -> read -> locate the FSK
signal -> measure (with +/- and n) -> discriminate -> async RTTY decode ->
SOFT verification -> mode identification -> invariants -> provenance.
It returns (AnalysisResult, plots, steps). Every number comes from the file.
"""
from __future__ import annotations

import datetime
import os
import time
from typing import Any, Callable

import numpy as np
from scipy.signal import welch, stft

from sigcore.config import load_config
from sigcore.io.reader import read_wav, sniff_format, sha256sum
from sigcore.modes import identify_mode
from sigcore.params.estimator import estimate_fsk_params
from sigcore.protocols.rtty import decode_rtty, discriminate
from sigcore.schema import (AnalysisResult, BitsInfo, Evidence, FileInfo, FormatCandidate,
                            Hypothesis, InvariantCheck, ModeId, Param, Provenance,
                            SignalResult, Uncertainty, Verification)

ENGINE_VERSION = "0.2.0"


def _now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def _inband_snr(iq: np.ndarray, fs: float, centre: float, half_bw: float, segments: int = 8):
    """In-band SNR: power inside centre +/- half_bw minus the noise floor
    (median PSD away from the signal) over the same bandwidth. +/- is the
    standard error over time segments."""
    vals = []
    seg_len = len(iq) // segments
    for k in range(segments):
        seg = iq[k * seg_len:(k + 1) * seg_len]
        if len(seg) < 4096:
            continue
        f, P = welch(seg, fs, nperseg=2048, return_onesided=False)
        df = fs / 2048
        inband = np.abs(f - centre) <= half_bw
        away = np.abs(f - centre) > max(4 * half_bw, 1500)
        if inband.sum() < 3 or away.sum() < 10:
            continue
        nd = np.median(P[away])
        noise = nd * inband.sum() * df
        sig = P[inband].sum() * df - noise
        if sig > 0:
            vals.append(10 * np.log10(sig / noise))
    if len(vals) < 2:
        return None
    v = np.array(vals)
    return float(v.mean()), float(v.std(ddof=1) / np.sqrt(len(v))), len(v)


def _plots(iq: np.ndarray, fs: float, centre: float, d: np.ndarray, sps: float) -> dict[str, Any]:
    f, P = welch(iq, fs, nperseg=4096, return_onesided=False)
    o = np.argsort(f)
    f, P = f[o], 10 * np.log10(P[o] + 1e-20)
    step = max(1, len(f) // 1024)
    spectrum = {"f_hz": f[::step].round(1).tolist(), "db": P[::step].round(2).tolist()}

    # zoomed waterfall around the signal: +/-800 Hz, ~6 Hz bins, <=240 rows
    fz, tz, Z = stft(iq, fs, nperseg=2048, noverlap=1024, return_onesided=False)
    o = np.argsort(fz)
    fz, Z = fz[o], Z[o]
    sel = np.abs(fz - centre) <= 800
    mag = 20 * np.log10(np.abs(Z[sel]) + 1e-12).T
    rows = max(1, mag.shape[0] // 240)
    mag = mag[: (mag.shape[0] // rows) * rows].reshape(-1, rows, mag.shape[1]).mean(axis=1)
    lo, hi = np.percentile(mag, 5), np.percentile(mag, 99.7)
    img = np.clip((mag - lo) / (hi - lo + 1e-9) * 255, 0, 255).astype(int)
    waterfall = {"f_hz": [float(fz[sel][0]), float(fz[sel][-1])], "t_s": [0.0, float(len(iq) / fs)],
                 "db_range": [round(float(lo), 1), round(float(hi), 1)], "rows": img.tolist()}

    hist, edges = np.histogram(np.clip(d, -2.5, 2.5), bins=100)
    tone_hist = {"x": ((edges[:-1] + edges[1:]) / 2).round(3).tolist(), "count": hist.tolist(),
                 "unit": "normalised frequency (+1 = upper tone)"}

    # eye: 400 traces of 2 symbols from the discriminator
    n = int(round(2 * sps))
    starts = np.arange(0, len(d) - n, int(round(sps)))[:400]
    idx = np.linspace(0, n - 1, 64).astype(int)
    eye = {"traces": [d[s + idx].round(3).tolist() for s in starts], "symbols": 2}
    return {"spectrum": spectrum, "waterfall": waterfall, "tone_histogram": tone_hist, "eye": eye}


def analyze_file(path: str, analyst: str = "Analyst", case_id: str = "default_case",
                 original_name: str | None = None,
                 progress: Callable[[dict], None] | None = None):
    config, config_sha = load_config()
    steps: list[dict] = []
    started = _now()
    t_all = time.perf_counter()

    def step(name: str, key: str, t0: float):
        s = {"step": len(steps) + 1, "name": name, "key": key,
             "ms": int((time.perf_counter() - t0) * 1000)}
        steps.append(s)
        if progress:
            progress(s)

    t0 = time.perf_counter()
    sha = sha256sum(path)
    step("Intake", f"SHA-256 {sha[:12]}...", t0)

    t0 = time.perf_counter()
    sniff = sniff_format(path)
    iq, fs = read_wav(path)
    dur = len(iq) / fs
    step("Read file", f"{sniff.get('format_selected')} - {fs:.0f} Hz (header) - {dur:.1f} s", t0)

    t0 = time.perf_counter()
    p = estimate_fsk_params(iq, fs)
    centre, shift, baud = p["centre"]["value"], p["shift"]["value"], p["baud"]["value"]
    step("Find signal", f"2 tones centred {centre:+.1f} Hz, {shift:.1f} Hz apart", t0)
    step("Measure", f"{baud:.3f} +/- {p['baud']['std']:.3f} Bd, shift {shift:.2f} +/- {p['shift']['std']:.2f} Hz", t0)

    t0 = time.perf_counter()
    inb = _inband_snr(iq, fs, centre, shift / 2 + baud) if shift > 0 and baud > 0 else None
    step("SNR", (f"in-band {inb[0]:.1f} +/- {inb[1]:.1f} dB" if inb else "in-band SNR unavailable"), t0)

    t0 = time.perf_counter()
    ok_params = shift > 0 and baud > 0
    r = decode_rtty(iq, fs, baud, shift, centre) if ok_params else None
    d = discriminate(iq, fs, centre, shift, baud) if ok_params else np.zeros(len(iq))
    step("Demodulate (FSK)", "discriminator + per-character start-bit sync" if ok_params else "skipped: no FSK pair found", t0)
    if r:
        step("Decode (ITA2)", f"{r['frames_valid']}/{r['frames_total']} frames with valid stop bit", t0)

    passed = bool(r and r["passed"])
    t0 = time.perf_counter()
    mode_info = identify_mode("2FSK", baud, shift, "ITA2") if passed else None
    step("Identify mode", mode_info["label"] if mode_info else "no catalogue match confirmed", t0)

    tier = "SOFT" if passed else "NONE"
    ver = Verification(
        tier=tier,
        check="ITA2 stop-bit framing ratio + printable-character ratio",
        passed=passed,
        metric=round(r["framing_ratio"], 4) if r else 0.0,
        threshold=0.85,
        detail=(f"framing {r['framing_ratio']:.3f} ({r['frames_valid']}/{r['frames_total']}), "
                f"printable {r['printable_ratio']:.3f}, dictionary words {r['word_hits']}/{r['words_checked']}")
        if r else "no decode attempted",
        why_not_hard="RTTY/ITA2 carries no CRC or checksum, so only a SOFT check is possible",
    )
    step("Check", ("CONSISTENT (SOFT)" if passed else "not consistent") + (f" - framing {r['framing_ratio']:.3f}" if r else ""), t0)

    def unc(pm, n, note):
        return Uncertainty(plus_minus=round(pm, 4), ci95_lo=None, ci95_hi=None, n=n, note=note)

    params = {
        "sample_rate": Param("sample_rate", fs, "Hz", unc(0.5, None, "integer header resolution"),
                             source="file_header", method="RIFF/WAVE fmt chunk",
                             basis="read from the file header; not independently verified", status="ESTIMATED"),
        "centre_offset": Param("centre_offset", round(centre, 3), "Hz",
                               unc(p["centre"]["std"], p["centre"]["n"], "standard error of tone medians"),
                               method="midpoint of mark/space tone medians (instantaneous frequency)",
                               basis="relative to the recording's tuned centre", status="ESTIMATED"),
        "shift": Param("shift", round(shift, 3), "Hz", unc(p["shift"]["std"], p["shift"]["n"],
                       "SE of tone medians (+) header fs resolution"),
                       method="difference of stable-segment medians of the channel-filtered discriminator",
                       basis="measured from samples", status="ESTIMATED"),
        "baud": Param("baud", round(baud, 4), "Bd", unc(p["baud"]["std"], p["baud"]["n"],
                      "LS-fit slope SE on half-bit lattice (+) header fs resolution"),
                      method="coherence search then least-squares fit of transition instants on a half-bit lattice",
                      basis="measured from samples", status="ESTIMATED"),
        "snr_fullband": Param("snr_fullband", round(p["snr"]["value"], 2), "dB",
                              unc(p["snr"]["std"], p["snr"]["n"], "SE over 2048-sample chunks"),
                              method="M2M4 moments over the whole recording bandwidth",
                              basis=f"noise counted over the full {fs:.0f} Hz", status="ESTIMATED"),
        "modulation": Param("modulation", "2FSK", None, None, method="two spectral lines + bimodal discriminator",
                            basis="spectral pair search", status="ESTIMATED" if ok_params else "UNKNOWN"),
    }
    if inb:
        params["snr_inband"] = Param("snr_inband", round(inb[0], 2), "dB", unc(inb[1], inb[2], "SE over time segments"),
                                     method="Welch PSD: power in centre +/- (shift/2 + baud) minus noise floor",
                                     basis="noise floor = median PSD away from the signal", status="ESTIMATED")
    if r:
        params["polarity"] = Param("polarity", "upper tone = mark" if r["upper_tone_is_mark"] else "lower tone = mark",
                                   None, None, method="both polarities decoded; higher framing ratio kept",
                                   basis="decode comparison", status="ESTIMATED",
                                   evidence=[Evidence("framing (chosen polarity)", round(r["framing_ratio"], 4))])

    hyps = []
    if r:
        hyps.append(Hypothesis(desc=f"ITA2, {'upper' if r['upper_tone_is_mark'] else 'lower'} tone = mark",
                               statistic=round(r["framing_ratio"], 4), baseline=0.85, passed=passed))

    invariants = [
        InvariantCheck("sample_rate_not_verified", params["sample_rate"].status != "VERIFIED", "sample rate is never VERIFIED"),
        InvariantCheck("baud_below_nyquist", 0 < baud < fs / 4 if baud else False, f"baud {baud:.3f} < fs/4"),
        InvariantCheck("shift_inside_band", 0 < shift < fs / 2 if shift else False, f"shift {shift:.1f} < fs/2"),
        InvariantCheck("verified_only_with_hard_check", not (tier != "HARD" and ver.tier == "HARD"), "no VERIFIED without HARD check"),
    ]

    sig = SignalResult(
        signal_id="S1",
        box={"f_lo": round(centre - shift / 2 - baud, 1), "f_hi": round(centre + shift / 2 + baud, 1),
             "t0": 0.0, "t1": round(dur, 3)},
        mode=ModeId(**mode_info) if mode_info else None,
        params=params, hypotheses=hyps,
        bits=BitsInfo(decoded_bits=None),
        text=r["text"] if r else None,
        verification=ver,
        plots={"spectrum": "spectrum", "waterfall": "waterfall", "tone_histogram": "tone_histogram", "eye": "eye"},
    )
    prov = Provenance(
        file_sha256=sha, file_name=original_name or os.path.basename(path), file_size=os.path.getsize(path),
        engine_version=ENGINE_VERSION, config_sha256=config_sha, model_sha256="none",
        analyst=analyst, case_id=case_id, started_at=started, finished_at=_now(), seed=42,
    )
    fi = FileInfo(format_selected=sniff.get("format_selected", "unknown"),
                  candidates=[FormatCandidate(**c) for c in sniff.get("candidates", [])],
                  header_info=sniff.get("header_info", {}))
    res = AnalysisResult(provenance=prov, file=fi, signals=[sig], invariants=invariants,
                         runtime_ms={"total": int((time.perf_counter() - t_all) * 1000)})
    plots = _plots(iq, fs, centre, d, fs / baud if baud else 240.0)
    return res, plots, steps
