import numpy as np

def estimate_fsk_params(iq: np.ndarray, fs: float):
    """Estimate shift, baud rate, and SNR for FSK signal."""
    # 1. Instantaneous frequency
    f_inst = np.angle(iq[1:] * np.conj(iq[:-1])) * (fs / (2 * np.pi))
    
    # Histogram to find shift
    counts, bins = np.histogram(f_inst, bins=100)
    # Find two largest peaks (modes)
    sorted_idx = np.argsort(counts)[::-1]
    peaks = []
    for idx in sorted_idx:
        # ensure peaks are somewhat separated
        if not peaks or all(abs(bins[idx] - p) > fs / 50 for p in peaks):
            peaks.append(bins[idx])
            if len(peaks) == 2:
                break
    
    if len(peaks) == 2:
        shift = float(abs(peaks[0] - peaks[1]))
    else:
        shift = 0.0

    # 2. Baud rate (Symbol rate)
    # Derivative of f_inst
    df = np.abs(np.diff(f_inst))
    from scipy.signal import correlate
    # Autocorrelation of df
    df = df - np.mean(df)
    corr = correlate(df, df, mode='full', method='fft')
    corr = corr[len(corr)//2:]
    
    # Find peaks in autocorrelation (ignoring zero-lag)
    # Search for peak corresponding to baud rate between 10 and 1000 Hz
    min_lag = int(fs / 1000)
    max_lag = int(fs / 10)
    if max_lag < len(corr):
        peak_lag = min_lag + np.argmax(corr[min_lag:max_lag])
        baud = float(fs / peak_lag)
    else:
        baud = 50.0

    # 3. SNR via M2M4
    m2 = np.mean(np.abs(iq)**2)
    m4 = np.mean(np.abs(iq)**4)
    # For constant modulus signal, E[|s|^4] = E[|s|^2]^2.
    # We use standard M2M4 estimator
    val = 2 * m2**2 - m4
    if val > 0:
        snr_linear = np.sqrt(val) / (m2 - np.sqrt(val) + 1e-12)
        snr_db = 10 * np.log10(snr_linear + 1e-12)
    else:
        snr_db = 10.0

    return shift, baud, snr_db
