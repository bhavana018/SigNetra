"""
SigNetra — UI Empty State Contract Tests (Core Rule §2: Never Fabricate Data)

Verifies:
1. Backend endpoints /api/history, /api/queue, and /api/gallery return empty lists [] when no recordings exist.
2. HomePage source code contains zero hard-coded recording filenames, frequencies, or mode results.
3. Proper empty state strings are present in HomePage when lists are empty.
"""

import os
import re
from server.app import get_history, get_queue, get_gallery


def test_api_empty_defaults():
    """Ensure backend endpoints return empty collections when no records exist."""
    history = get_history()
    queue = get_queue()
    gallery = get_gallery()

    assert history == [], f"Expected empty history, got: {history}"
    assert queue == [], f"Expected empty queue, got: {queue}"
    assert gallery == [], f"Expected empty gallery, got: {gallery}"


def test_homepage_no_hardcoded_data():
    """
    Ensure web/src/pages/HomePage.tsx does not hard-code mock recordings or measurements.
    (Core Rule §2: All displayed numbers and files must be computed from actual input).
    """
    home_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "web",
        "src",
        "pages",
        "HomePage.tsx",
    )
    assert os.path.exists(home_path), f"HomePage.tsx not found at {home_path}"

    with open(home_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Forbidden hard-coded strings (from mockups)
    forbidden_patterns = [
        r"dwd_rtty",
        r"10100\.8\s*kHz",
        r"518\s*kHz",
        r"KiwiSDR\s+Pinneberg",
        r"KiwiSDR\s+Coastal",
        r"synth_bpsk",
        r"RTTY\s+50/450",
        r"BPSK\s+1200",
        r"16QAM\s+·\s+Watterson",
        r"capture_0927",
    ]

    found_violations = []
    for pat in forbidden_patterns:
        matches = re.findall(pat, content, re.IGNORECASE)
        if matches:
            found_violations.append((pat, matches))

    assert not found_violations, f"Found hard-coded mock data in HomePage.tsx: {found_violations}"

    # Required honest empty states
    assert "No active jobs" in content, "Missing empty queue state"
    assert "No sample recordings added yet" in content, "Missing empty gallery state"
    assert "No past analyses recorded yet" in content, "Missing empty history state"
