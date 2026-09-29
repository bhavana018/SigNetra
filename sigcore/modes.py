import yaml
import os
from typing import Optional

def load_mode_profiles():
    config_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config", "signetra.yaml"
    )
    with open(config_path, "r") as f:
        config = yaml.safe_load(f)
    return config.get("mode_profiles", {})

def identify_mode(modulation: str, baud: float, shift: float, framing: str) -> Optional[dict]:
    profiles = load_mode_profiles()
    
    best_profile = None
    best_score = 0.0
    
    for key, p in profiles.items():
        if p.get("modulation") != modulation:
            continue
        if p.get("framing") != framing:
            continue
            
        baud_err = abs(p.get("baud", 0) - baud)
        shift_err = abs(p.get("shift", 0) - shift)
        
        if baud_err < 5 and shift_err < 50:
            # Matches
            score = 1.0 - (baud_err / 5.0) * 0.5 - (shift_err / 50.0) * 0.5
            if score > best_score:
                best_score = score
                best_profile = {
                    "label": p.get("label"),
                    "profile": key,
                    "match_score": round(score, 3)
                }
                
    return best_profile
