"""End-to-end analyze_file() on synthetic files (the real recording is not in git)."""
import numpy as np

from scripts.verify_rtty_synth import generate_rtty_iq, write_iq_wav
from sigcore.analyze import analyze_file


def _write(tmp_path, name, iq, fs=12000):
    fn = str(tmp_path / name)
    write_iq_wav(fn, list(iq.real), list(iq.imag), fs)
    return fn


def test_analyze_synthetic_rtty(tmp_path):
    rng = np.random.default_rng(42)
    i, q, fs, _ = generate_rtty_iq("RYRYRYRYRYRYRYRY", baud=50.0, shift=450.0, fs=12000)
    iq = (np.array(i) + 1j * np.array(q)) * 0.5
    iq = iq * np.exp(2j * np.pi * 150.0 * np.arange(len(iq)) / fs)
    iq += (rng.standard_normal(len(iq)) + 1j * rng.standard_normal(len(iq))) * 0.05
    res, plots, steps = analyze_file(_write(tmp_path, "synth_rtty.wav", iq))
    s = res.signals[0]
    assert s.verification.tier == "SOFT" and s.verification.passed
    assert s.text == "RYRYRYRYRYRYRYRY"
    assert s.mode is not None and "50 Bd" in s.mode.label
    assert abs(s.params["baud"].value - 50.0) < 0.05
    assert abs(s.params["centre_offset"].value - 150.0) < 3.0
    assert s.params["sample_rate"].status != "VERIFIED"
    for p in s.params.values():
        if p.uncertainty is not None and p.name != "sample_rate":
            assert p.uncertainty.plus_minus and p.uncertainty.plus_minus > 0, p.name
    assert all(inv.passed for inv in res.invariants)
    assert len(res.provenance.file_sha256) == 64
    assert plots["waterfall"]["rows"] and plots["spectrum"]["db"]
    assert [st["name"] for st in steps][0] == "Intake"


def test_analyze_noise_is_not_consistent(tmp_path):
    rng = np.random.default_rng(7)
    iq = (rng.standard_normal(24000) + 1j * rng.standard_normal(24000)) * 0.1
    res, plots, steps = analyze_file(_write(tmp_path, "synth_noise.wav", iq))
    s = res.signals[0]
    assert not s.verification.passed
    assert s.verification.tier != "HARD"
    assert s.mode is None
