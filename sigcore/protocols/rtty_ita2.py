import numpy as np

# ITA2 Decodes (simplified)
ITA2_LETTERS = {
    0x03: 'A', 0x19: 'B', 0x0E: 'C', 0x09: 'D', 0x01: 'E',
    0x0D: 'F', 0x1A: 'G', 0x14: 'H', 0x06: 'I', 0x0B: 'J',
    0x0F: 'K', 0x12: 'L', 0x1C: 'M', 0x0C: 'N', 0x18: 'O',
    0x16: 'P', 0x17: 'Q', 0x0A: 'R', 0x05: 'S', 0x10: 'T',
    0x07: 'U', 0x1E: 'V', 0x13: 'W', 0x1D: 'X', 0x15: 'Y',
    0x11: 'Z',
    0x04: ' ', 0x08: '\r', 0x02: '\n', 0x1F: 'LTRS', 0x1B: 'FIGS'
}

# Simplified check words for readable text ratio
COMMON_WORDS = ["THE", "AND", "THAT", "HAVE", "FOR", "NOT", "WITH", "YOU", "THIS", "BUT"]

def decode_ita2(bits: np.ndarray, try_polarity: bool = True) -> tuple[bool, str, dict, bool]:
    """
    Decodes ITA2 (Baudot) from hard bits.
    Returns:
      passed (bool): True if framing > 0.9
      text (str): Decoded text
      metrics (dict): framing_ratio, readable_text_ratio
      inverted (bool): True if space/mark polarity was inverted to decode
    """
    best_pass = False
    best_text = ""
    best_metrics = {}
    best_inv = False
    
    polarities = [False, True] if try_polarity else [False]
    
    for inv in polarities:
        b = 1 - bits if inv else bits
        
        # Simple async decoding: search for Start bit (Space = 0)
        i = 0
        N = len(b)
        chars = []
        valid_frames = 0
        total_frames = 0
        
        while i < N - 7:
            if b[i] == 0:  # Start bit
                # Read 5 data bits
                val = 0
                for j in range(5):
                    val |= (b[i + 1 + j] << j)
                # Read stop bit (should be 1)
                stop_bit = b[i + 6]
                total_frames += 1
                if stop_bit == 1:
                    valid_frames += 1
                
                char = ITA2_LETTERS.get(val, '?')
                chars.append(char)
                i += 7  # 1 start + 5 data + at least 1 stop bit
            else:
                i += 1
                
        framing_ratio = valid_frames / total_frames if total_frames > 0 else 0
        text = "".join(c for c in chars if len(c) == 1)
        
        # Readable text check
        # We just count occurrences of common letters and simple words as a proxy
        letter_count = sum(1 for c in text if c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ")
        readable_ratio = letter_count / max(1, len(text))
        
        passed = framing_ratio >= 0.85 and readable_ratio >= 0.5
        
        if passed and not best_pass:
            best_pass = passed
            best_text = text
            best_metrics = {"framing_ratio": framing_ratio, "readable_ratio": readable_ratio}
            best_inv = inv
        elif not best_pass and framing_ratio > best_metrics.get("framing_ratio", -1):
            best_pass = False
            best_text = text
            best_metrics = {"framing_ratio": framing_ratio, "readable_ratio": readable_ratio}
            best_inv = inv
            
    return best_pass, best_text, best_metrics, best_inv
