import numpy as np
import os
import sys

from sigcore.io.reader import read_wav, sniff_format
from sigcore.params.estimator import estimate_fsk_params
from sigcore.demod.fsk import demodulate_fsk
from sigcore.protocols.rtty_ita2 import decode_ita2
from sigcore.protocols.rtty import decode_rtty
from scripts.verify_rtty_synth import generate_rtty_iq, write_iq_wav

TEXT = "RYRYRYRYRYRYRYRY"

def check_signal(tmp_path, name, true_baud, true_shift, true_snr=10.0, fs=12000, offset_hz=0.0):
    np.random.seed(1234)
    filename = str(tmp_path / f"synth_{name}.wav")
    i_s, q_s, rate, sps = generate_rtty_iq(TEXT, baud=true_baud, shift=true_shift, fs=fs)
    if offset_hz:
        rot = np.exp(2j * np.pi * offset_hz * np.arange(len(i_s)) / fs)
        z = (np.array(i_s) + 1j * np.array(q_s)) * rot
        i_s, q_s = list(z.real), list(z.imag)
    
    # Scale down before adding noise to avoid clipping in write_iq_wav (which causes SNR bias)
    i_s = np.array(i_s) * 0.5
    q_s = np.array(q_s) * 0.5
    
    # Add noise
    noise_var = np.var(i_s) / (10 ** (true_snr / 10.0))
    i_s += np.random.randn(len(i_s)) * np.sqrt(noise_var)
    q_s += np.random.randn(len(q_s)) * np.sqrt(noise_var)
    
    write_iq_wav(filename, list(i_s), list(q_s), rate)
    
    # Format check restored
    sniff = sniff_format(filename)
    assert sniff["format_selected"] == "wav"
    
    iq, fs = read_wav(filename)
    params = estimate_fsk_params(iq, fs)
    shift = params["shift"]["value"]
    shift_std = params["shift"]["std"]
    baud = params["baud"]["value"]
    baud_std = params["baud"]["std"]
    snr = params["snr"]["value"]
    snr_std = params["snr"]["std"]
    
    # 95% interval checks (true value falls within measured +/- 2*uncertainty)
    assert abs(shift - true_shift) <= max(3.0, 2 * shift_std), f"Shift {shift} misses {true_shift}"
    assert abs(baud - true_baud) <= max(1.0, 2 * baud_std), f"Baud {baud} misses {true_baud}"
    assert abs(snr - true_snr) <= max(1.0, 2 * snr_std), f"SNR {snr} misses {true_snr}"
    
    # Uncertainty ceiling and non-zero checks
    assert 0.0 < shift_std <= 5.0, f"Shift std {shift_std} invalid" 
    assert 0.0 < baud_std <= 1.0, f"Baud std {baud_std} invalid"
    assert 0.0 < snr_std <= 1.5, f"SNR std {snr_std} invalid"
    
    # Centre frequency must be measured too (within 3 Hz of the applied offset)
    centre = params["centre"]["value"]
    assert abs(centre - offset_hz) <= 3.0, f"Centre {centre} misses {offset_hz}"

    r = decode_rtty(iq, fs, baud, shift, centre)
    assert r["passed"], r
    assert r["text"] == TEXT, f"decoded {r['text']!r}"
    # generator puts mark on the LOWER tone; decoder must discover that
    assert r["upper_tone_is_mark"] is False
    
    print(f"| {true_baud:^8.2f} | {baud:^8.2f} ± {baud_std:<6.2f} | {true_shift:^8.2f} | {shift:^8.2f} ± {shift_std:<6.2f} | {true_snr:^8.2f} | {snr:^8.2f} ± {snr_std:<6.2f} |")

def test_rtty_dwd(tmp_path):
    print("\n| True Bd  | Meas Bd ± std | True Hz  | Meas Hz ± std | True SNR | Meas SNR |")
    print("|----------|---------------|----------|---------------|----------|----------|")
    check_signal(tmp_path, "dwd", 50.0, 450.0)

def test_rtty_amateur(tmp_path):
    check_signal(tmp_path, "amateur", 45.45, 170.0)

def test_rtty_custom_75_300(tmp_path):
    check_signal(tmp_path, "75_300", 75.0, 300.0)

def test_rtty_custom_100_200(tmp_path):
    check_signal(tmp_path, "100_200", 100.0, 200.0)

def test_rtty_dwd_with_offset(tmp_path):
    check_signal(tmp_path, "dwd_offset", 50.0, 450.0, offset_hz=317.0)


def test_noise(tmp_path):
    np.random.seed(5678)
    filename = str(tmp_path / "synth_noise.wav")
    fs = 12000
    i_s = np.random.randn(fs).astype(np.float32) * 0.1
    q_s = np.random.randn(fs).astype(np.float32) * 0.1
    write_iq_wav(filename, i_s, q_s, fs)
    
    iq, fs = read_wav(filename)
    params = estimate_fsk_params(iq, fs)
    shift = params["shift"]["value"]
    baud = params["baud"]["value"]
    soft, hard = demodulate_fsk(iq, fs, baud, shift)
    passed, text, metrics, inv = decode_ita2(hard, try_polarity=True)
    assert not passed
    r = decode_rtty(iq, fs, baud if baud > 0 else 50.0, shift if shift > 0 else 450.0,
                    params.get("centre", {}).get("value", 0.0))
    assert not r["passed"]

