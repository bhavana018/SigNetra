import numpy as np
import os
import sys

from sigcore.io.reader import read_wav, sniff_format
from sigcore.params.estimator import estimate_fsk_params
from sigcore.demod.fsk import demodulate_fsk
from sigcore.protocols.rtty_ita2 import decode_ita2
from scripts.verify_rtty_synth import generate_rtty_iq, write_iq_wav

def test_rtty_dwd():
    filename = "test_dwd.wav"
    i_s, q_s, rate, sps = generate_rtty_iq("RYRYRYRYRYRYRYRY", baud=50.0, shift=450.0, fs=12000)
    write_iq_wav(filename, i_s, q_s, rate)
    
    iq, fs = read_wav(filename)
    sniff = sniff_format(filename)
    assert sniff["format_selected"] == "wav"
    
    shift, baud, snr = estimate_fsk_params(iq, fs)
    assert abs(shift - 450.0) < 50
    assert abs(baud - 50.0) < 5
    
    soft, hard = demodulate_fsk(iq, fs, baud, shift)
    passed, text, metrics, inv = decode_ita2(hard, try_polarity=True)
    assert passed
    assert "RYRY" in text
    
    os.remove(filename)
    print("DWD 50/450 Test Passed")

def test_rtty_amateur():
    filename = "test_amateur.wav"
    i_s, q_s, rate, sps = generate_rtty_iq("RYRYRYRYRYRYRYRY", baud=45.45, shift=170.0, fs=12000)
    write_iq_wav(filename, i_s, q_s, rate)
    
    iq, fs = read_wav(filename)
    shift, baud, snr = estimate_fsk_params(iq, fs)
    assert abs(shift - 170.0) < 20
    assert abs(baud - 45.45) < 5
    
    soft, hard = demodulate_fsk(iq, fs, baud, shift)
    passed, text, metrics, inv = decode_ita2(hard, try_polarity=True)
    assert passed
    assert "RYRY" in text
    
    os.remove(filename)
    print("Amateur 45.45/170 Test Passed")

def test_noise():
    filename = "test_noise.wav"
    # Generate pure noise
    fs = 12000
    i_s = np.random.randn(fs).astype(np.float32) * 0.1
    q_s = np.random.randn(fs).astype(np.float32) * 0.1
    write_iq_wav(filename, i_s, q_s, fs)
    
    iq, fs = read_wav(filename)
    shift, baud, snr = estimate_fsk_params(iq, fs)
    soft, hard = demodulate_fsk(iq, fs, baud, shift)
    passed, text, metrics, inv = decode_ita2(hard, try_polarity=True)
    assert not passed
    
    os.remove(filename)
    print("Pure Noise Test Passed (UNKNOWN)")

if __name__ == "__main__":
    test_rtty_dwd()
    test_rtty_amateur()
    test_noise()
    print("All slice 3A synthetic tests passed.")
