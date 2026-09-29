import numpy as np

def estimate_fsk_params(iq: np.ndarray, fs: float):
    """Estimate shift, baud rate, and SNR for FSK signal."""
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

    # 3. SNR via M2M4 with chunking for uncertainty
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
        "snr": {"value": snr_db, "std": snr_std, "n": snr_n}
    }
