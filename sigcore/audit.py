"""
SigNetra — Append-Only Forensic Audit Log (SPEC §4)

Maintains an immutable, append-only JSON Lines record of all ingest, format
choices, analyst overrides, analysis runs, and report exports for each case.
Stored at: data/results/<case_id>/audit.jsonl
"""

from __future__ import annotations

import datetime
import json
import os
import re
from typing import Any

DEFAULT_RESULTS_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "results"
)


def _sanitize_case_id(case_id: str) -> str:
    """Sanitize case_id to prevent path traversal vulnerabilities."""
    cleaned = re.sub(r"[^a-zA-Z0-9_\-\.]", "_", case_id.strip())
    if not cleaned or cleaned.startswith("."):
        return "default_case"
    return cleaned


def _get_audit_file_path(case_id: str, results_dir: str = DEFAULT_RESULTS_DIR) -> str:
    safe_case = _sanitize_case_id(case_id)
    case_dir = os.path.join(results_dir, safe_case)
    os.makedirs(case_dir, exist_ok=True)
    return os.path.join(case_dir, "audit.jsonl")


def log_event(
    case_id: str,
    event_type: str,
    analyst: str,
    details: dict[str, Any],
    results_dir: str = DEFAULT_RESULTS_DIR,
) -> dict[str, Any]:
    """
    Append an immutable event to the case audit log.
    
    Returns the recorded event dictionary.
    """
    timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
    record = {
        "timestamp": timestamp,
        "case_id": _sanitize_case_id(case_id),
        "event_type": event_type,
        "analyst": analyst or "Analyst",
        "details": details,
    }
    
    file_path = _get_audit_file_path(case_id, results_dir)
    with open(file_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, default=str) + "\n")
        
    return record


def read_audit_log(case_id: str, results_dir: str = DEFAULT_RESULTS_DIR) -> list[dict[str, Any]]:
    """Read all chronological records from the case audit log."""
    file_path = _get_audit_file_path(case_id, results_dir)
    if not os.path.exists(file_path):
        return []
    
    records = []
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    records.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
    return records


# Convenience Helpers

def log_intake(
    case_id: str,
    file_sha256: str,
    file_name: str,
    file_size: int,
    analyst: str = "Analyst",
    results_dir: str = DEFAULT_RESULTS_DIR,
) -> dict[str, Any]:
    return log_event(
        case_id=case_id,
        event_type="intake",
        analyst=analyst,
        details={
            "file_sha256": file_sha256,
            "file_name": file_name,
            "file_size": file_size,
        },
        results_dir=results_dir,
    )


def log_format_choice(
    case_id: str,
    format_selected: str,
    score: float,
    analyst: str = "Analyst",
    results_dir: str = DEFAULT_RESULTS_DIR,
) -> dict[str, Any]:
    return log_event(
        case_id=case_id,
        event_type="format_choice",
        analyst=analyst,
        details={
            "format_selected": format_selected,
            "score": score,
        },
        results_dir=results_dir,
    )


def log_override(
    case_id: str,
    param_name: str,
    old_value: Any,
    new_value: Any,
    analyst: str = "Analyst",
    results_dir: str = DEFAULT_RESULTS_DIR,
) -> dict[str, Any]:
    return log_event(
        case_id=case_id,
        event_type="override",
        analyst=analyst,
        details={
            "param_name": param_name,
            "old_value": old_value,
            "new_value": new_value,
        },
        results_dir=results_dir,
    )


def log_analysis_run(
    case_id: str,
    config_sha256: str,
    status_summary: str,
    runtime_ms: int,
    analyst: str = "Analyst",
    results_dir: str = DEFAULT_RESULTS_DIR,
) -> dict[str, Any]:
    return log_event(
        case_id=case_id,
        event_type="analysis_run",
        analyst=analyst,
        details={
            "config_sha256": config_sha256,
            "status_summary": status_summary,
            "runtime_ms": runtime_ms,
        },
        results_dir=results_dir,
    )


def log_export(
    case_id: str,
    export_format: str,
    target_signal: str = "all",
    analyst: str = "Analyst",
    results_dir: str = DEFAULT_RESULTS_DIR,
) -> dict[str, Any]:
    return log_event(
        case_id=case_id,
        event_type="export",
        analyst=analyst,
        details={
            "export_format": export_format,
            "target_signal": target_signal,
        },
        results_dir=results_dir,
    )
