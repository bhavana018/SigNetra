"""
SigNetra — Invariants & Pipeline Orchestrator Unit Tests
"""

from sigcore.invariants import check_invariants
from sigcore.pipeline import AnalysisPipeline
from sigcore.stage import BaseStage, StageResult
from sigcore.schema import (
    AnalysisResult,
    FileInfo,
    ModeId,
    Param,
    Provenance,
    SignalResult,
    Uncertainty,
    Verification,
)


class MockStage(BaseStage):
    def __init__(self, name: str, step: int, return_success: bool = True):
        super().__init__(name, step)
        self.return_success = return_success

    def run(self, context, previous_results):
        return StageResult(
            stage_name=self.name,
            step_number=self.step_number,
            duration_ms=10,
            success=self.return_success,
            summary=f"Completed {self.name}",
            key_numbers={"step": self.step_number},
        )


def test_pipeline_execution_and_partial_rerun():
    """Verify sequential execution and partial rerun from step n."""
    pipe = AnalysisPipeline()
    pipe.register_stage(MockStage("read_file", 1))
    pipe.register_stage(MockStage("find_signals", 2))
    pipe.register_stage(MockStage("measure_params", 3))

    context = {}
    results = pipe.run(context, from_step=1)
    assert len(results) == 3
    assert results["read_file"].success is True
    assert results["find_signals"].success is True
    assert results["measure_params"].success is True

    # Test rerun from step 2
    context["previous_results"] = dict(results)
    rerun_results = pipe.run(context, from_step=2)
    assert len(rerun_results) == 3


def test_invariants_enforcement():
    """Verify sanity invariants evaluate bounds and statuses accurately."""
    prov = Provenance(
        file_sha256="1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef",
        file_name="rec.wav",
        file_size=5000,
        engine_version="0.1.0",
        config_sha256="cfg123",
        model_sha256="mod123",
    )
    sig = SignalResult(
        signal_id="S1",
        box={"f_lo": 0, "f_hi": 1000},
        params={
            "sample_rate": Param("sample_rate", 12000, "Hz", status="ESTIMATED", basis="Baud lattice match"),
            "bandwidth_99": Param("bandwidth_99", 560, "Hz", status="ESTIMATED", basis="PSD integration"),
            "bandwidth_3db": Param("bandwidth_3db", 470, "Hz", status="ESTIMATED", basis="3dB cutoff"),
            "symbol_rate": Param("symbol_rate", 50.0, "baud", status="ESTIMATED", uncertainty=Uncertainty(plus_minus=0.2)),
            "rf_center": Param("rf_center", None, status="UNAVAILABLE", source="dsp_estimate", basis="Baseband IQ"),
        },
        verification=Verification(tier="SOFT", check="ITA2", passed=True),
    )
    res = AnalysisResult(provenance=prov, file=FileInfo("int16_le"), signals=[sig])
    
    checks = check_invariants(res)
    assert all(c.passed for c in checks), f"Failed invariant: {[c for c in checks if not c.passed]}"
