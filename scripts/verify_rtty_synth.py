#!/usr/bin/env python3
"""
SigNetra — Synthetic RTTY Generation & Verification Smoke Test (Phase 1.5)

Generates a standard 50 Baud, 450 Hz shift 2FSK RTTY IQ signal (ITA2 'RYRY'),
writes it as a stereo 16-bit PCM WAV (Ch0=I, Ch1=Q), and reads it back to
verify sample rate, duration, power, and spectral tone separation.

Uses Python standard library (wave, struct, math) so it runs offline with zero dependencies.
"""

import math
import os
import struct
import sys
import wave

# ITA2 Letter Shift 5-bit codes (LSB-first)
ITA2_LETTERS = {
    'R': [0, 1, 0, 1, 0],
    'Y': [1, 0, 1, 0, 1],
}

def generate_rtty_iq(text: str = "RYRY", baud: float = 50.0, shift: float = 450.0, fs: int = 12000):
    """Synthesize continuous-phase 2FSK IQ baseband for text."""
    samples_per_bit = int(round(fs / baud))
    mark_freq = -shift / 2.0  # -225 Hz
    space_freq = shift / 2.0  # +225 Hz
    
    # Build bitstream: 1.0 start bit (space=0), 5 data bits, 1.5 stop bits (mark=1)
    bit_sequence = []
    # Preamble: 8 mark bits
    for _ in range(8):
        bit_sequence.append((1, int(round(samples_per_bit))))
        
    for char in text:
        bits = ITA2_LETTERS.get(char, [1, 1, 1, 1, 1])
        # Start bit: space (0)
        bit_sequence.append((0, int(round(samples_per_bit))))
        # 5 data bits
        for b in bits:
            bit_sequence.append((b, int(round(samples_per_bit))))
        # Stop bits: mark (1) for 1.5 bit periods
        bit_sequence.append((1, int(round(1.5 * samples_per_bit))))
        
    # Generate continuous-phase samples
    i_samples = []
    q_samples = []
    phase = 0.0
    
    for bit_val, n_samples in bit_sequence:
        freq = mark_freq if bit_val == 1 else space_freq
        d_phase = 2.0 * math.pi * freq / fs
        for _ in range(n_samples):
            i_samples.append(math.cos(phase))
            q_samples.append(math.sin(phase))
            phase += d_phase
            if phase > math.pi:
                phase -= 2.0 * math.pi
            elif phase < -math.pi:
                phase += 2.0 * math.pi
                
    return i_samples, q_samples, fs, samples_per_bit

def write_iq_wav(filename: str, i_samples: list[float], q_samples: list[float], fs: int):
    """Write stereo 16-bit PCM WAV (Ch0=I, Ch1=Q)."""
    os.makedirs(os.path.dirname(os.path.abspath(filename)), exist_ok=True)
    scale = 32767.0 * 0.8  # 80% full scale
    
    with wave.open(filename, 'wb') as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(fs)
        
        raw_bytes = bytearray()
        for i_val, q_val in zip(i_samples, q_samples):
            i_int = int(max(-32768, min(32767, round(i_val * scale))))
            q_int = int(max(-32768, min(32767, round(q_val * scale))))
            raw_bytes.extend(struct.pack('<hh', i_int, q_int))
        wf.writeframes(raw_bytes)

def read_and_verify_iq_wav(filename: str, expected_baud: float = 50.0, expected_shift: float = 450.0):
    """Read back and verify IQ WAV integrity and tone separation."""
    assert os.path.exists(filename), f"File {filename} does not exist"
    
    with wave.open(filename, 'rb') as wf:
        n_channels = wf.getnchannels()
        samp_width = wf.getsampwidth()
        fs = wf.getframerate()
        n_frames = wf.getnframes()
        raw_frames = wf.readframes(n_frames)
        
    assert n_channels == 2, f"Expected 2 channels (stereo IQ), got {n_channels}"
    assert samp_width == 2, f"Expected 16-bit audio (2 bytes), got {samp_width}"
    assert fs == 12000, f"Expected fs=12000, got {fs}"
    assert n_frames > 0, "Empty WAV file"
    
    # Unpack samples
    fmt = f"<{n_frames * 2}h"
    pcm_data = struct.unpack(fmt, raw_frames)
    i_data = [pcm_data[2 * k] / 32768.0 for k in range(n_frames)]
    q_data = [pcm_data[2 * k + 1] / 32768.0 for k in range(n_frames)]
    
    # 1. Check signal power
    power = sum(i * i + q * q for i, q in zip(i_data, q_data)) / n_frames
    assert power > 0.1, f"Signal power too low: {power}"
    
    # 2. Spectral energy check via Goertzel algorithm at key frequencies
    def goertzel_mag(samples_i, samples_q, target_freq, sample_rate):
        """Measure complex tone magnitude at target frequency."""
        w = 2.0 * math.pi * target_freq / sample_rate
        re_sum = 0.0
        im_sum = 0.0
        # Analyze first 6000 samples (~0.5s)
        n_eval = min(len(samples_i), 6000)
        for n in range(n_eval):
            theta = -w * n
            c = math.cos(theta)
            s = math.sin(theta)
            # (i + j*q) * (c + j*s)
            re_sum += samples_i[n] * c - samples_q[n] * s
            im_sum += samples_i[n] * s + samples_q[n] * c
        return math.hypot(re_sum, im_sum) / n_eval

    # Check tone magnitudes at Mark (-225 Hz), Space (+225 Hz), and Off-tone (+1000 Hz)
    mag_mark = goertzel_mag(i_data, q_data, -expected_shift / 2.0, fs)
    mag_space = goertzel_mag(i_data, q_data, expected_shift / 2.0, fs)
    mag_off = goertzel_mag(i_data, q_data, 1000.0, fs)
    
    assert mag_mark > 0.05, f"Mark tone energy too low: {mag_mark}"
    assert mag_space > 0.05, f"Space tone energy too low: {mag_space}"
    assert mag_off < 0.02, f"Off-band tone energy unexpectedly high: {mag_off}"
    
    duration = n_frames / fs
    print(f"VERIFICATION SUCCESSFUL:")
    print(f"  File: {filename}")
    print(f"  Channels: {n_channels} (Stereo IQ: I=Ch0, Q=Ch1)")
    print(f"  Sample Rate: {fs} Hz")
    print(f"  Frames: {n_frames} ({duration:.2f} s)")
    print(f"  Average Power: {power:.4f}")
    print(f"  Tone Mark (-{expected_shift/2:.1f} Hz) Mag: {mag_mark:.4f}")
    print(f"  Tone Space (+{expected_shift/2:.1f} Hz) Mag: {mag_space:.4f}")
    print(f"  Tone Off-band (1000 Hz) Mag: {mag_off:.4f} (Suppression: {20*math.log10(mag_mark/mag_off):.1f} dB)")
    print(f"  Implied Baud: {expected_baud} Bd, Shift: {expected_shift} Hz")
    return True

if __name__ == "__main__":
    test_wav = os.path.join(os.path.dirname(__file__), "..", "data", "test_rtty_50_450.wav")
    print(f"1. Synthesizing 50 Bd / 450 Hz RTTY 'RYRY' at fs=12000 Hz...")
    i_s, q_s, rate, sps = generate_rtty_iq("RYRY", baud=50.0, shift=450.0, fs=12000)
    
    print(f"2. Writing {len(i_s)} IQ samples to {test_wav}...")
    write_iq_wav(test_wav, i_s, q_s, rate)
    
    print(f"3. Reading back and verifying WAV parameters...")
    read_and_verify_iq_wav(test_wav, expected_baud=50.0, expected_shift=450.0)
    print("Verification completed without errors.")
