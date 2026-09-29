"""
SigNetra — Phase 2 Architecture & Skeleton Unit Tests

Validates:
1. SPEC §4 Schema construction, serialization, and round-trip deserialization.
2. Append-only forensic audit log operations.
3. YAML config safe loading, validation, and SHA-256 calculation.
4. FastAPI health and system status endpoints.
"""

import os
import tempfile
import pytest

from sigcore.schema import (
    AnalysisResult,
    BitsInfo,
    Evidence,
    FileInfo,
    FormatCandidate,
    Hypothesis,
    InvariantCheck,
    ModeId,
    Param,
    Provenance,
    SignalResult,
    Uncertainty,
    Verification,
)
from sigcore.audit import (
    log_intake,
    log_format_choice,
    log_override,
    log_analysis_run,
    log_export,
    read_audit_log,
)
from sigcore.config import load_config
from server.app import get_health, get_system_info


def test_schema_round_trip():
    """Verify AnalysisResult dataclass round-trip serialization and deserialization."""
    prov = Provenance(
        file_sha256="abc1234567890",
        file_name="test_signal.iq",
        file_size=10240,
        engine_version="0.1.0",
        config_sha256="cfg987654321",
        model_sha256="mod555666777",
        analyst="Analyst Jams",
        case_id="CASE-101",
        seed=12345,
    )
    file_info = FileInfo(
        format_selected="int16_le",
        candidates=[
            FormatCandidate("int16_le", 0.95, 0.94, 1.01, 0.0, "Excellent fit"),
            FormatCandidate("uint8", 0.30, 0.31, 1.63, 0.04, "High clipping"),
        ],
    )
    sig = SignalResult(
        signal_id="S1",
        box={"f_lo": -300, "f_hi": 300, "t0": 0.0, "t1": 10.0},
        mode=ModeId("RTTY · 50 Bd / 450 Hz · ITA2", "dwd_rtty", 0.99),
        params={
            "symbol_rate": Param(
                name="symbol_rate",
                value=50.0,
                unit="baud",
                uncertainty=Uncertainty(plus_minus=0.2, ci95_lo=49.8, ci95_hi=50.2, n=2400),
                source="dsp_estimate",
                method="Transition-interval histogram",
                basis="n = 2,400 transitions",
                status="ESTIMATED",
                evidence=[Evidence("transition_peak", 240.0, 240.0)],
            ),
        },
        verification=Verification(
            tier="SOFT",
            check="ITA2 framing + text plausibility",
            passed=True,
            metric=0.987,
            threshold=0.90,
            detail="valid on 1,393 of 1,412 chars",
            why_not_hard="RTTY has no CRC",
        ),
    )
    res = AnalysisResult(
        provenance=prov,
        file=file_info,
        signals=[sig],
        invariants=[InvariantCheck("kurtosis_bound", True, "kurtosis <= crest_factor^2")],
    )

    # Serialize to JSON and parse back
    json_str = res.to_json()
    assert "RTTY · 50 Bd / 450 Hz · ITA2" in json_str
    assert "CASE-101" in json_str

    res_back = AnalysisResult.from_json(json_str)
    assert res_back.provenance.case_id == "CASE-101"
    assert res_back.signals[0].signal_id == "S1"
    assert res_back.signals[0].params["symbol_rate"].value == 50.0
    assert res_back.signals[0].params["symbol_rate"].uncertainty.plus_minus == 0.2
    assert res_back.signals[0].verification.tier == "SOFT"
    assert res_back.signals[0].verification.passed is True


def test_audit_log_append_only():
    """Verify that case audit log appends entries without mutating prior lines."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        case = "CASE_AUDIT_TEST"
        
        # 1. Log intake
        e1 = log_intake(case, "hash1", "rec.wav", 1000, "Analyst A", results_dir=tmp_dir)
        # 2. Log format choice
        e2 = log_format_choice(case, "int16_le", 0.94, "Analyst A", results_dir=tmp_dir)
        # 3. Log override
        e3 = log_override(case, "sample_rate", 8000, 12000, "Analyst B", results_dir=tmp_dir)

        records = read_audit_log(case, results_dir=tmp_dir)
        assert len(records) == 3
        assert records[0]["event_type"] == "intake"
        assert records[1]["event_type"] == "format_choice"
        assert records[2]["event_type"] == "override"
        assert records[2]["details"]["new_value"] == 12000
        assert records[2]["analyst"] == "Analyst B"


def test_config_safe_load():
    """Verify safe loading and SHA-256 calculation for config/signetra.yaml."""
    cfg, cfg_hash = load_config()
    assert isinstance(cfg, dict)
    assert len(cfg_hash) == 64  # valid SHA-256 hex string
    assert cfg["server"]["host"] == "127.0.0.1"
    assert cfg["server"]["port"] == 8000
    assert "2FSK" in cfg["catalogues"]["modulations"]
    assert "dwd_rtty" in cfg["mode_profiles"]


def test_server_endpoints():
    """Verify health and system status endpoints."""
    health = get_health()
    assert health["status"] == "ok"
    assert health["offline"] is True

    system = get_system_info()
    assert system["offline"] is True
    assert system["bind_host"] == "127.0.0.1"
    assert system["catalogue"]["modulations"] == 10
    assert system["catalogue"]["interleavers"] == 4
    assert system["catalogue"]["fec_codes"] == 4
    assert system["classification_marking"] == "UNCLASSIFIED · DEMO DATA"
