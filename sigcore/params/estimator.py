import numpy as np

def _locate_fsk_pair(iq: np.ndarray, fs: float):
    """Find the strongest spectral line and its FSK partner (100-1000 Hz away,
    within 15 dB). Returns (centre_hz, separation_hz) or (None, None)."""
    from scipy.signal import welch
    nper = int(min(8192, max(256, len(iq) // 8)))
    f, P = welch(iq, fs, nperseg=nper, return_onesided=False)
    o = np.argsort(f)
    f, P = f[o], 10 * np.log10(P[o] + 1e-20)
    i1 = int(np.argmax(P))
    sep = np.abs(f - f[i1])
    region = (sep >= 100) & (sep <= 1000)
    if not np.any(region):
        return None, None
    i2 = int(np.flatnonzero(region)[np.argmax(P[region])])
    if P[i2] < P[i1] - 15 or P[i1] - np.median(P) < 10:
        return None, None
    return float((f[i1] + f[i2]) / 2), float(abs(f[i1] - f[i2]))


def _refine_baud(t: np.ndarray, coarse: float, fs: float):
    """Refine the symbol rate from transition instants t (s).

    Transitions of async RTTY fall on a half-bit lattice (1.5-bit stop
    elements), so we fit t_k = a + n_k * (T/2). Step 1: coherence search
    |mean exp(j*2*pi*2b*t)| around the coarse value. Step 2: least-squares
    line fit on the lattice indices with outlier rejection; its slope
    standard error gives the statistical uncertainty. A systematic term for
    the header sample-rate resolution (+/-0.5 Hz) is added in quadrature.
    Returns (baud, std, n) or None."""
    if len(t) < 20 or coarse <= 0:
        return None
    t = t - t[0]
    grid = np.arange(0.8 * coarse, 1.2 * coarse, 0.01)
    coh = np.abs(np.exp(2j * np.pi * np.outer(2 * grid, t)).mean(axis=1))
    b = grid[int(np.argmax(coh))]
    fine = np.arange(b - 0.02, b + 0.02, 0.0005)
    coh = np.abs(np.exp(2j * np.pi * np.outer(2 * fine, t)).mean(axis=1))
    b = fine[int(np.argmax(coh))]
    phase = np.angle(np.exp(2j * np.pi * 2 * b * t).mean()) / (2 * np.pi * 2 * b)
    keep = np.ones(len(t), bool)
    for _ in range(3):
        n = np.round((t - phase) * 2 * b)
        A = np.vstack([n[keep], np.ones(keep.sum())]).T
        sol, *_ = np.linalg.lstsq(A, t[keep], rcond=None)
        half_T, a = sol
        resid = t - (a + n * half_T)
        keep = np.abs(resid) < half_T / 4
        if keep.sum() < 20:
            return None
    A = np.vstack([n[keep], np.ones(keep.sum())]).T
    sol, res, *_ = np.linalg.lstsq(A, t[keep], rcond=None)
    half_T = sol[0]
    r = t[keep] - A @ sol
    dof = max(1, keep.sum() - 2)
    s2 = float(r @ r) / dof
    se_half_T = np.sqrt(s2 / np.sum((n[keep] - n[keep].mean()) ** 2))
    T = 2 * half_T
    baud = 1.0 / T
    se_baud = 2 * se_half_T / T**2
    sys_fs = baud * 0.5 / fs
    return float(baud), float(np.hypot(se_baud, sys_fs)), int(keep.sum())


def estimate_fsk_params(iq: np.ndarray, fs: float):
    """Estimate centre, shift, baud rate, and SNR for an FSK signal."""
    raw_iq = iq
    centre0, sep0 = _locate_fsk_pair(iq, fs)
    if centre0 is not None:
        from scipy.signal import firwin, fftconvolve
        nn = np.arange(len(iq))
        bb = iq * np.exp(-2j * np.pi * centre0 * nn / fs)
        h = firwin(int(fs / 25) | 1, min(sep0 / 2 + 200, 0.45 * fs), fs=fs)
        iq = fftconvolve(bb, h, mode="same")
    else:
        centre0 = 0.0
    # 1. & 2. Shift and Baud rate using instantaneous frequency
    f_inst = np.angle(iq[1:] * np.conj(iq[:-1])) * (fs / (2 * np.pi))
    from scipy.signal import butter, lfilter
    
    # Low-pass filter to reject out-of-band noise for transition and tone measurement
    b, a = butter(4, 200 / (fs / 2), 'low')
    f_inst_smooth = lfilter(b, a, f_inst)
    
    # Baud estimation (Zero crossings)
    mean_f = np.mean(f_inst_smooth)
    crossings = np.where(np.diff(np.sign(f_inst_smooth - mean_f)))[0]
    intervals = np.diff(crossings) / fs
    
    # Keep intervals between 10 Bd and 200 Bd
    valid_intervals = intervals[(intervals > 0.005) & (intervals < 0.1)]
    
    if len(valid_intervals) > 0:
        counts, bins = np.histogram(valid_intervals, bins=100)
        mode_interval = bins[np.argmax(counts)]
        
        baud_estimates = []
        for inv in valid_intervals:
            k = round(inv / mode_interval)
            if k > 0 and abs(inv - k * mode_interval) < 0.2 * mode_interval:
                baud_estimates.append(k / inv)
                
        if baud_estimates:
            baud_val = float(np.mean(baud_estimates))
            baud_n = len(baud_estimates)
            # Standard error of the mean
            baud_std = float(np.std(baud_estimates) / np.sqrt(baud_n)) if baud_n > 1 else 0.0
        else:
            baud_val = 0.0
            baud_std = 0.0
            baud_n = 0
    else:
        baud_val = 0.0 # Fallback
        baud_std = 0.0
        baud_n = 0

    # Refine on the half-bit lattice (interpolated transition instants)
    sgn = f_inst_smooth - mean_f
    idx = np.flatnonzero(np.sign(sgn[:-1]) != np.sign(sgn[1:]))
    if len(idx) > 0:
        frac = sgn[idx] / (sgn[idx] - sgn[idx + 1] + 1e-12)
        t_cross = (idx + frac) / fs
        ref = _refine_baud(t_cross, baud_val, fs)
        if ref is not None:
            baud_val, baud_std, baud_n = ref

    # Shift estimation (Tone clustering on stable regions)
    df = np.abs(np.diff(f_inst_smooth))
    # Select the 30% most stable points (smallest derivative)
    stable = df < np.percentile(df, 30)
    
    # Points belonging to Mark/Space tone
    f_stable = f_inst_smooth[:-1][stable]
    high_stable = f_stable[f_stable > mean_f]
    low_stable = f_stable[f_stable < mean_f]
    
    if len(high_stable) > 0 and len(low_stable) > 0:
        shift_val = float(np.median(high_stable) - np.median(low_stable))
        # Standard error of the medians
        std_high = np.std(high_stable) / np.sqrt(len(high_stable))
        std_low = np.std(low_stable) / np.sqrt(len(low_stable))
        shift_std = float(1.253 * (std_high + std_low))
        shift_n = len(high_stable) + len(low_stable)
    else:
        shift_val = 0.0
        shift_std = 0.0
        shift_n = 0

    centre = centre0
    if len(high_stable) > 0 and len(low_stable) > 0:
        centre = float(centre0 + (np.median(high_stable) + np.median(low_stable)) / 2)
    # systematic term: header sample-rate resolution (+/-0.5 Hz)
    if shift_val > 0:
        shift_std = float(np.hypot(shift_std, shift_val * 0.5 / fs))

    iq = raw_iq
    # 3. SNR via M2M4 with chunking for uncertainty (full recording bandwidth)
    chunk_size = 2048
    n_chunks = max(1, len(iq) // chunk_size)
    snr_estimates = []
    
    for i in range(n_chunks):
        chunk = iq[i*chunk_size : (i+1)*chunk_size]
        if len(chunk) < 512:
            continue
        m2 = np.mean(np.abs(chunk)**2)
        m4 = np.mean(np.abs(chunk)**4)
        val = 2 * m2**2 - m4
        if val > 0:
            snr_linear = np.sqrt(val) / (m2 - np.sqrt(val) + 1e-12)
            snr_estimates.append(float(10 * np.log10(snr_linear + 1e-12)))
            
    if snr_estimates:
        snr_db = float(np.mean(snr_estimates))
        snr_n = len(snr_estimates)
        # Standard error of the mean
        snr_std = float(np.std(snr_estimates) / np.sqrt(snr_n)) if snr_n > 1 else 0.0
    else:
        # Fallback to whole signal if chunks failed
        m2 = np.mean(np.abs(iq)**2)
        m4 = np.mean(np.abs(iq)**4)
        val = 2 * m2**2 - m4
        if val > 0:
            snr_linear = np.sqrt(val) / (m2 - np.sqrt(val) + 1e-12)
            snr_db = float(10 * np.log10(snr_linear + 1e-12))
        else:
            snr_db = 10.0
        snr_std = 0.0
        snr_n = 1

    return {
        "shift": {"value": shift_val, "std": shift_std, "n": shift_n},
        "baud": {"value": baud_val, "std": baud_std, "n": baud_n},
        "snr": {"value": snr_db, "std": snr_std, "n": snr_n},
        "centre": {"value": centre, "std": shift_std / 2, "n": shift_n},
    }
