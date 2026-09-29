import numpy as np

def demodulate_fsk(iq: np.ndarray, fs: float, baud: float, shift: float) -> tuple[np.ndarray, np.ndarray]:
    """
    Demodulate 2FSK into soft LLRs and hard bits.
    Returns:
      soft_llrs: positive for mark, negative for space (ambiguous polarity)
      hard_bits: 1 for mark, 0 for space
    """
    # 1. FM Discriminator
    f_inst = np.angle(iq[1:] * np.conj(iq[:-1])) * (fs / (2 * np.pi))
    
    # 2. Clock recovery / sampling
    sps = fs / baud
    # Find optimum sampling phase (simple max variance or derivative energy)
    # Actually, we can just resample and use a simple early-late or just take middle samples.
    # For a smoke test, we can just sample at sps spacing starting from a phase that aligns with transitions.
    
    # Very simple symbol synchronizer (Open loop)
    N = len(f_inst)
    n_syms = int(N / sps)
    
    soft_llrs = np.zeros(n_syms)
    
    # A simple matched filter (integrate and dump)
    # Start sampling at half a symbol period to avoid transitions
    offset = int(sps / 2)
    win = int(sps / 2)
    for i in range(n_syms):
        start = int(i * sps) + offset - int(win / 2)
        end = min(start + win, N)
        if start < N and start >= 0:
            soft_llrs[i] = np.mean(f_inst[start:end])
            
    # Hard bits
    # We will assume soft_llrs > 0 means bit 1, < 0 means bit 0
    # Polarity is ambiguous, we return one polarity, decoder tries both
    hard_bits = (soft_llrs > 0).astype(np.uint8)
    
    return soft_llrs, hard_bits
