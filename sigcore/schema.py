"""
SigNetra — Result Schema & Data Structures (SPEC §4)

Defines all core dataclasses representing signals, parameters, evidence,
verifications, provenance, and analysis results.

All public API endpoints and UI state are serialized from these models.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from typing import Any, Literal

Status = Literal[
    "VERIFIED",
    "CONSISTENT",
    "ESTIMATED",
    "CONFLICT",
    "ANALYST_SET",
    "UNKNOWN",
    "UNAVAILABLE",
]

ParamSource = Literal[
    "file_header",
    "metadata_hint",
    "analyst_set",
    "dsp_estimate",
    "classifier",
    "hypothesis_search",
    "decode_check",
]

VerificationTier = Literal["HARD", "SOFT", "NONE"]


@dataclass
class Uncertainty:
    """Statistical bounds and confidence interval for an estimated parameter."""
    plus_minus: float | None = None
    ci95_lo: float | None = None
    ci95_hi: float | None = None
    n: int | None = None
    note: str | None = None


@dataclass
class Evidence:
    """Explainable supporting number or plot reference for a parameter."""
    label: str
    value: Any
    expected: Any = None
    plot_ref: str | None = None


@dataclass
class Param:
    """A measured, classified, or analyst-set signal parameter with provenance."""
    name: str
    value: Any
    unit: str | None = None
    uncertainty: Uncertainty | None = None
    source: ParamSource = "dsp_estimate"
    method: str = ""
    basis: str = ""
    confidence: float | None = None  # Calibrated [0.0, 1.0] (classifier only) or None
    status: Status = "ESTIMATED"
    evidence: list[Evidence] = field(default_factory=list)
    candidates: list[dict[str, Any]] = field(default_factory=list)


@dataclass
class Verification:
    """Proof of demodulated and decoded payload correctness."""
    tier: VerificationTier = "NONE"
    check: str = ""
    passed: bool = False
    metric: float = 0.0
    threshold: float = 0.0
    detail: str = ""
    why_not_hard: str | None = None


@dataclass
class ModeId:
    """Identified modulation or transmission profile."""
    label: str
    profile: str
    match_score: float = 1.0


@dataclass
class Hypothesis:
    """An interleaver / FEC / protocol configuration evaluated by the pipeline."""
    desc: str
    statistic: float | None = None
    baseline: float | None = None
    passed: bool = False
    pruned_by: str | None = None


@dataclass
class BitsInfo:
    """Bitstream data and header/payload boundaries."""
    raw_bits: str | list[int] | None = None
    deinterleaved_bits: str | list[int] | None = None
    decoded_bits: str | list[int] | None = None
    header_span: tuple[int, int] | list[int] | None = None
    payload_span: tuple[int, int] | list[int] | None = None


@dataclass
class SignalResult:
    """Complete analysis results for one detected signal region."""
    signal_id: str
    box: dict[str, Any]  # {"f_lo": ..., "f_hi": ..., "t0": ..., "t1": ...}
    mode: ModeId | None = None
    params: dict[str, Param] = field(default_factory=dict)
    hypotheses: list[Hypothesis] = field(default_factory=list)
    bits: BitsInfo | None = None
    text: str | None = None
    verification: Verification = field(default_factory=Verification)
    plots: dict[str, str] = field(default_factory=dict)


@dataclass
class Provenance:
    """Forensic chain-of-custody and execution metadata."""
    file_sha256: str
    file_name: str
    file_size: int
    engine_version: str
    config_sha256: str
    model_sha256: str
    analyst: str = "Analyst"
    case_id: str | None = None
    overrides: list[dict[str, Any]] = field(default_factory=list)
    started_at: str = ""
    finished_at: str = ""
    seed: int = 42


@dataclass
class FormatCandidate:
    """Candidate file format evaluated by the format sniffer."""
    format_name: str
    score: float
    floor_flatness: float
    iq_balance: float
    clipping_ratio: float
    notes: str = ""


@dataclass
class FileInfo:
    """File ingestion and format detection details."""
    format_selected: str
    candidates: list[FormatCandidate] = field(default_factory=list)
    header_info: dict[str, Any] = field(default_factory=dict)
    filename_hints: dict[str, Any] = field(default_factory=dict)


@dataclass
class InvariantCheck:
    """Sanity invariant validation record."""
    name: str
    passed: bool
    detail: str


@dataclass
class AnalysisResult:
    """Top-level immutable analysis result for an ingested recording."""
    provenance: Provenance
    file: FileInfo
    signals: list[SignalResult] = field(default_factory=list)
    invariants: list[InvariantCheck] = field(default_factory=list)
    ground_truth: dict[str, Any] | None = None
    runtime_ms: dict[str, int] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Convert entire AnalysisResult dataclass tree to a plain dict."""
        return asdict(self)

    def to_json(self, indent: int = 2) -> str:
        """Serialize to formatted JSON."""
        return json.dumps(self.to_dict(), indent=indent, default=str, ensure_ascii=False)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> AnalysisResult:
        """Reconstruct AnalysisResult from dict."""
        prov_data = data.get("provenance", {})
        provenance = Provenance(**prov_data)

        file_data = data.get("file", {})
        cand_list = [FormatCandidate(**c) for c in file_data.get("candidates", [])]
        file_info = FileInfo(
            format_selected=file_data.get("format_selected", ""),
            candidates=cand_list,
            header_info=file_data.get("header_info", {}),
            filename_hints=file_data.get("filename_hints", {}),
        )

        signals = []
        for s in data.get("signals", []):
            mode = ModeId(**s["mode"]) if s.get("mode") else None
            ver_data = s.get("verification", {})
            ver = Verification(**ver_data) if ver_data else Verification()
            bits = BitsInfo(**s["bits"]) if s.get("bits") else None
            hyps = [Hypothesis(**h) for h in s.get("hypotheses", [])]

            params = {}
            for pname, pdata in s.get("params", {}).items():
                unc_data = pdata.get("uncertainty")
                unc = Uncertainty(**unc_data) if unc_data else None
                ev_list = [Evidence(**e) for e in pdata.get("evidence", [])]
                p_copy = dict(pdata)
                p_copy.pop("uncertainty", None)
                p_copy.pop("evidence", None)
                params[pname] = Param(
                    uncertainty=unc,
                    evidence=ev_list,
                    **p_copy,
                )

            signals.append(
                SignalResult(
                    signal_id=s.get("signal_id", "S1"),
                    box=s.get("box", {}),
                    mode=mode,
                    params=params,
                    hypotheses=hyps,
                    bits=bits,
                    text=s.get("text"),
                    verification=ver,
                    plots=s.get("plots", {}),
                )
            )

        invariants = [InvariantCheck(**inv) for inv in data.get("invariants", [])]

        return cls(
            provenance=provenance,
            file=file_info,
            signals=signals,
            invariants=invariants,
            ground_truth=data.get("ground_truth"),
            runtime_ms=data.get("runtime_ms", {}),
        )

    @classmethod
    def from_json(cls, json_str: str) -> AnalysisResult:
        """Deserialize from JSON string."""
        return cls.from_dict(json.loads(json_str))
