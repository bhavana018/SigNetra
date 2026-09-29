import hashlib
import os
import struct
import wave
import numpy as np
import scipy.io.wavfile as wavfile
from scipy.signal import hilbert

def sha256sum(filename: str) -> str:
    h = hashlib.sha256()
    b = bytearray(128 * 1024)
    mv = memoryview(b)
    with open(filename, 'rb', buffering=0) as f:
        while n := f.readinto(mv):
            h.update(mv[:n])
    return h.hexdigest()

def read_wav(filename: str) -> tuple[np.ndarray, float]:
    """Reads WAV and returns complex IQ array and sample rate."""
    fs, data = wavfile.read(filename)
    if data.ndim == 2 and data.shape[1] == 2:
        # Stereo: Ch0 = I, Ch1 = Q
        if data.dtype == np.int16:
            iq = (data[:, 0].astype(np.float32) + 1j * data[:, 1].astype(np.float32)) / 32768.0
        else:
            iq = data[:, 0] + 1j * data[:, 1]
    elif data.ndim == 1 or data.shape[1] == 1:
        # Mono: Real signal
        if data.dtype == np.int16:
            real = data.astype(np.float32) / 32768.0
        else:
            real = data
        iq = hilbert(real)
    else:
        raise ValueError(f"Unsupported WAV format: {data.shape}")
    return iq, float(fs)

def sniff_format(filename: str) -> dict:
    """Sniff the format. For WAV, just return 'wav' and exact fs."""
    ext = os.path.splitext(filename)[1].lower()
    if ext == '.wav':
        with wave.open(filename, 'rb') as wf:
            fs = float(wf.getframerate())
        return {
            "format_selected": "wav",
            "candidates": [{"format_name": "wav", "score": 1.0, "floor_flatness": 0.0, "iq_balance": 1.0, "clipping_ratio": 0.0}],
            "header_info": {"sample_rate": fs}
        }
    return {
        "format_selected": "cu8",
        "candidates": [],
        "header_info": {}
    }
