"""
SigNetra — Configuration Loader (Safe YAML)

Loads and validates system configuration from config/signetra.yaml.
Calculates SHA-256 hash of active configuration for provenance tracking.
Enforces safe YAML loading (rejects unsafe tags).
"""

from __future__ import annotations

import hashlib
import os
from typing import Any
import yaml

DEFAULT_CONFIG_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config", "signetra.yaml"
)

_CACHED_CONFIG: dict[str, Any] | None = None
_CACHED_HASH: str | None = None


def load_config(config_path: str = DEFAULT_CONFIG_PATH, reload: bool = False) -> tuple[dict[str, Any], str]:
    """
    Safely load configuration file using yaml.safe_load and compute its SHA-256.
    
    Returns:
        (config_dict, config_sha256)
    """
    global _CACHED_CONFIG, _CACHED_HASH
    
    if not reload and _CACHED_CONFIG is not None and _CACHED_HASH is not None:
        return _CACHED_CONFIG, _CACHED_HASH
        
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Configuration file not found: {config_path}")
        
    with open(config_path, "rb") as f:
        raw_bytes = f.read()
        config_sha256 = hashlib.sha256(raw_bytes).hexdigest()
        
    config_dict = yaml.safe_load(raw_bytes.decode("utf-8"))
    if not isinstance(config_dict, dict):
        raise ValueError(f"Invalid YAML configuration format in {config_path}")
        
    _CACHED_CONFIG = config_dict
    _CACHED_HASH = config_sha256
    return config_dict, config_sha256
