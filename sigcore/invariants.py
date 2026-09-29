"""
SigNetra — Sanity Invariants Enforcement (SPEC §11)

Validates that all reported parameters adhere to physical and mathematical bounds.
A violated invariant raises an error in tests and records a failed InvariantCheck in the UI.
"""

from __future__ import annotations

from typing import Any
from sigcore.schema import AnalysisResult, InvariantCheck


def check_invariants(result: AnalysisResult) -> list[InvariantCheck]:
    """
    Evaluate all sanity invariants on an AnalysisResult instance.
    
    Returns:
        List of InvariantCheck records with passed status and diagnostic details.
    """
    checks: list[InvariantCheck] = []

    # 1. Intake SHA-256 presence
    sha = result.provenance.file_sha256
    has_sha = bool(sha and len(sha) == 64)
    checks.append(
        InvariantCheck(
            name="file_sha256_present",
            passed=has_sha,
            detail="File SHA-256 computed on intake" if has_sha else "Missing intake SHA-256",
        )
    )

    for sig in result.signals:
        sid = sig.signal_id
        params = sig.params

        # 2. Verification consistency: VERIFIED requires HARD tier passed; CONSISTENT requires SOFT
        ver = sig.verification
        if ver.tier == "HARD":
            passed_hard = ver.passed
            checks.append(
                InvariantCheck(
                    name=f"{sid}_hard_verification_consistency",
                    passed=passed_hard,
                    detail=f"HARD verification check '{ver.check}' passed={passed_hard}",
                )
            )
        elif ver.tier == "SOFT":
            passed_soft = ver.passed
            checks.append(
                InvariantCheck(
                    name=f"{sid}_soft_verification_consistency",
                    passed=passed_soft,
                    detail=f"SOFT verification check '{ver.check}' passed={passed_soft}",
                )
            )

        # 3. Sample rate status is never VERIFIED
        if "sample_rate" in params:
            fs_param = params["sample_rate"]
            fs_not_verified = fs_param.status != "VERIFIED"
            checks.append(
                InvariantCheck(
                    name=f"{sid}_sample_rate_never_verified",
                    passed=fs_not_verified,
                    detail=f"sample_rate status is {fs_param.status} (never VERIFIED)",
                )
            )

        # 4. RF Centre frequency is UNAVAILABLE unless source is file_header
        if "rf_center" in params:
            rf = params["rf_center"]
            if rf.source != "file_header":
                rf_ok = rf.status == "UNAVAILABLE"
            else:
                rf_ok = True
            checks.append(
                InvariantCheck(
                    name=f"{sid}_rf_center_availability",
                    passed=rf_ok,
                    detail=f"rf_center status={rf.status}, source={rf.source}",
                )
            )

        # 5. Bandwidth sanity: -3 dB BW <= 99% Occupied BW
        if "bandwidth_99" in params and "bandwidth_3db" in params:
            bw99 = float(params["bandwidth_99"].value or 0)
            bw3 = float(params["bandwidth_3db"].value or 0)
            bw_ok = (bw3 <= bw99) and (bw99 > 0)
            checks.append(
                InvariantCheck(
                    name=f"{sid}_bandwidth_bounds",
                    passed=bw_ok,
                    detail=f"3dB BW ({bw3:.1f}) <= 99% BW ({bw99:.1f})",
                )
            )

        # 6. Symbol rate <= 2 * bandwidth_99 (Nyquist limit rough bound)
        if "symbol_rate" in params and "bandwidth_99" in params:
            sr = float(params["symbol_rate"].value or 0)
            bw99 = float(params["bandwidth_99"].value or 1)
            sr_ok = sr <= (2.5 * bw99)  # 2.5x with roll-off margin
            checks.append(
                InvariantCheck(
                    name=f"{sid}_symbol_rate_bandwidth_bound",
                    passed=sr_ok,
                    detail=f"Symbol rate ({sr:.1f} Bd) <= 2.5 * BW ({bw99:.1f} Hz)",
                )
            )

        # 7. Every ESTIMATED numeric parameter must have an uncertainty or reason in basis
        for pname, p in params.items():
            if p.status == "ESTIMATED" and isinstance(p.value, (int, float)):
                has_unc = (p.uncertainty is not None and p.uncertainty.plus_minus is not None) or bool(p.basis)
                checks.append(
                    InvariantCheck(
                        name=f"{sid}_{pname}_uncertainty_or_basis",
                        passed=has_unc,
                        detail=f"{pname} carries honest uncertainty or basis justification",
                    )
                )

    return checks
