"""
SigNetra — FastAPI Server (SPEC §8)

Binds strictly to 127.0.0.1 (never 0.0.0.0). Fully offline with no external requests.
Handles file uploads with random server-side filenames, case audit trail,
system status, and analysis queue stubs.
"""

from __future__ import annotations

import hashlib
import json
import os
import uuid
from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from sigcore.audit import log_intake, read_audit_log
from sigcore.config import load_config

# Load system configuration and its SHA-256 hash
config, config_sha256 = load_config()

app = FastAPI(
    title="SigNetra API",
    description="Offline Signal Analysis Workbench for NTRO",
    version=config.get("server", {}).get("engine_version", "0.1.0"),
)

# Strict CORS: only local dev origins allowed (never wildcard *)
cors_origins = config.get("server", {}).get(
    "cors_origins",
    ["http://127.0.0.1:5173", "http://localhost:5173"],
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _data(*parts: str) -> str:
    """Data directory (override with SIGNETRA_DATA_DIR, e.g. in tests)."""
    return os.path.join(os.environ.get("SIGNETRA_DATA_DIR", os.path.join(_ROOT, "data")), *parts)


@app.get("/api/health")
def get_health() -> dict[str, Any]:
    """Health check endpoint confirming offline 127.0.0.1 operation."""
    return {
        "status": "ok",
        "offline": True,
        "engine_version": config.get("server", {}).get("engine_version", "0.1.0"),
    }


@app.get("/api/system")
def get_system_info() -> dict[str, Any]:
    """Report engine version, catalogue sizes, config hash, and air-gap status."""
    cat = config.get("catalogues", {})
    sec = config.get("security", {})
    
    model_sha256_expected = sec.get("model_sha256", "")
    model_dir = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "models"
    )
    
    model_hash_valid = False
    if model_sha256_expected and os.path.exists(model_dir):
        for fname in os.listdir(model_dir):
            fpath = os.path.join(model_dir, fname)
            if not os.path.isfile(fpath) or os.path.getsize(fpath) == 0:
                continue  # an empty placeholder is never a model
            with open(fpath, "rb") as f:
                h = hashlib.sha256(f.read()).hexdigest()
            if h == model_sha256_expected:
                model_hash_valid = True
                break
                
    return {
        "engine_version": config.get("server", {}).get("engine_version", "0.1.0"),
        "offline": True,
        "bind_host": config.get("server", {}).get("host", "127.0.0.1"),
        "config_sha256": config_sha256,
        "model_sha256": model_sha256_expected,
        "model_hash_valid": model_hash_valid,
        "catalogue": {
            "modulations": len(cat.get("modulations", [])),
            "interleavers": len(cat.get("interleavers", [])),
            "fec_codes": len(cat.get("fec_codes", [])),
            "sync_words": len(cat.get("sync_words", [])),
        },
        "classification_marking": config.get("server", {}).get(
            "classification_marking", "UNCLASSIFIED · DEMO DATA"
        ),
    }


# ---------------------------------------------------------------- analysis jobs
import re as _re
import threading
import time as _time
from concurrent.futures import ThreadPoolExecutor

from sigcore.analyze import analyze_file
from sigcore.audit import log_event

ROOT = _ROOT
_EXEC = ThreadPoolExecutor(max_workers=1)          # one worker: jobs run in order
_JOBS: dict[str, dict[str, Any]] = {}
_LOCK = threading.Lock()
_SAFE = _re.compile(r"^[A-Za-z0-9_\-\.]+$")


def _safe_case(case_id: str) -> str:
    c = _re.sub(r"[^A-Za-z0-9_\-\.]", "_", (case_id or "").strip())
    return c if c and not c.startswith(".") else "default_case"


def _run_job(job_id: str) -> None:
    job = _JOBS[job_id]
    job["status"] = "running"
    job["started"] = _time.time()

    def progress(step: dict) -> None:
        with _LOCK:
            job["steps"].append(step)
            job["log"].append(f"{step['name']}: {step['key']}")

    try:
        res, plots, _steps = analyze_file(job["path"], analyst=job["analyst"], case_id=job["case_id"],
                                          original_name=job["name"], progress=progress)
        case_dir = os.path.join(_data("results"), job["case_id"])
        os.makedirs(case_dir, exist_ok=True)
        with open(os.path.join(case_dir, f"{job_id}.json"), "w", encoding="utf-8") as f:
            f.write(res.to_json())
        with open(os.path.join(case_dir, f"{job_id}.plots.json"), "w", encoding="utf-8") as f:
            json.dump({**plots, "steps": _steps}, f)
        sig = res.signals[0]
        log_event(job["case_id"], "analysis_run", job["analyst"], {
            "job_id": job_id, "file_sha256": res.provenance.file_sha256, "file_name": job["name"],
            "engine_version": res.provenance.engine_version, "config_sha256": res.provenance.config_sha256,
            "mode": sig.mode.label if sig.mode else None, "tier": sig.verification.tier,
            "passed": sig.verification.passed}, results_dir=_data("results"))
        job["status"] = "done"
    except Exception as exc:  # show a short message, never a stack trace or path
        job["status"] = "error"
        job["error"] = type(exc).__name__ + ": " + str(exc)[:160].replace(ROOT, "")
        job["log"].append("error: " + job["error"])
    job["finished"] = _time.time()


def _enqueue(path: str, name: str, case_id: str, analyst: str) -> dict[str, Any]:
    job_id = uuid.uuid4().hex[:12]
    job = {"job_id": job_id, "name": name, "path": path, "case_id": _safe_case(case_id),
           "analyst": analyst or "Analyst", "status": "queued", "steps": [], "log": [],
           "total_steps": 9, "created": _time.time()}
    with _LOCK:
        _JOBS[job_id] = job
    _EXEC.submit(_run_job, job_id)
    return _public(job)


def _public(job: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in job.items() if k != "path"}


@app.post("/api/analyze/{file_id}")
def analyze_upload(file_id: str, case_id: str = "default_case", analyst: str = "Analyst",
                   name: str | None = None) -> dict[str, Any]:
    """Queue analysis of a previously uploaded file (server-side random name)."""
    if not _SAFE.match(file_id):
        raise HTTPException(status_code=400, detail="Bad file id")
    path = os.path.join(_data("uploads"), file_id)
    if not os.path.isfile(path):
        raise HTTPException(status_code=404, detail="File not found")
    return _enqueue(path, (name or file_id)[:120], case_id, analyst)


@app.post("/api/gallery/{file_name}/analyze")
def analyze_gallery(file_name: str, case_id: str = "default_case", analyst: str = "Analyst") -> dict[str, Any]:
    """Queue analysis of a gallery recording that is listed with a provenance sidecar."""
    if not _SAFE.match(file_name):
        raise HTTPException(status_code=400, detail="Bad file name")
    for category in ("real", "synthetic"):
        path = os.path.join(_data("gallery"), category, file_name)
        if os.path.isfile(path) and os.path.isfile(os.path.splitext(path)[0] + ".json"):
            return _enqueue(path, file_name, case_id, analyst)
    raise HTTPException(status_code=404, detail="Not in gallery")


@app.get("/api/jobs/{job_id}")
def get_job(job_id: str) -> dict[str, Any]:
    job = _JOBS.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Unknown job")
    return _public(job)


def _find_result(job_id: str, suffix: str) -> str:
    if not _SAFE.match(job_id):
        raise HTTPException(status_code=400, detail="Bad id")
    if os.path.isdir(_data("results")):
        for case in os.listdir(_data("results")):
            p = os.path.join(_data("results"), case, job_id + suffix)
            if os.path.isfile(p):
                return p
    raise HTTPException(status_code=404, detail="No result")


@app.get("/api/results/{job_id}")
def get_result(job_id: str) -> dict[str, Any]:
    with open(_find_result(job_id, ".json"), encoding="utf-8") as f:
        return json.load(f)


@app.get("/api/results/{job_id}/plots")
def get_result_plots(job_id: str) -> dict[str, Any]:
    with open(_find_result(job_id, ".plots.json"), encoding="utf-8") as f:
        return json.load(f)


@app.get("/api/queue")
def get_queue() -> list[dict[str, Any]]:
    """Return queued, running, and recently completed jobs (this server session)."""
    with _LOCK:
        jobs = sorted(_JOBS.values(), key=lambda j: j["created"], reverse=True)
    return [_public(j) for j in jobs[:20]]


@app.get("/api/history")
def get_history() -> list[dict[str, Any]]:
    """Return summary list of past analyses from results directory."""
    results_dir = _data("results")
    if not os.path.exists(results_dir):
        return []

    history = []
    for root, _, files in os.walk(results_dir):
        for fname in files:
            if fname.endswith(".json") and not fname.endswith(("provenance.json", ".plots.json")):
                fpath = os.path.join(root, fname)
                try:
                    with open(fpath, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    prov = data.get("provenance", {})
                    sigs = data.get("signals", [])
                    first_sig = sigs[0] if sigs else {}
                    mode_info = first_sig.get("mode", {})
                    ver_info = first_sig.get("verification", {})
                    history.append(
                        {
                            "job_id": os.path.splitext(fname)[0],
                            "file_name": prov.get("file_name", fname),
                            "sha256": prov.get("file_sha256", "")[:8],
                            "case_id": prov.get("case_id", "default"),
                            "mode": mode_info.get("label", "Unknown"),
                            "status": "VERIFIED" if ver_info.get("tier") == "HARD" and ver_info.get("passed") else ("CONSISTENT" if ver_info.get("tier") == "SOFT" and ver_info.get("passed") else "ESTIMATED"),
                            "check": ver_info.get("check"),
                            "timestamp": prov.get("finished_at", prov.get("started_at", "")),
                        }
                    )
                except Exception:
                    continue
    history.sort(key=lambda h: h.get("timestamp") or "", reverse=True)
    return history


@app.get("/api/gallery")
def get_gallery() -> list[dict[str, Any]]:
    """Return real and synthetic sample recordings present in data/gallery/ with sidecars."""
    gallery_dir = _data("gallery")
    if not os.path.exists(gallery_dir):
        return []

    samples = []
    for category in ["real", "synthetic"]:
        cat_dir = os.path.join(gallery_dir, category)
        if not os.path.exists(cat_dir):
            continue
        for fname in os.listdir(cat_dir):
            if fname.endswith(".json"):
                fpath = os.path.join(cat_dir, fname)
                wav = os.path.join(cat_dir, fname[:-5] + ".wav")
                if not os.path.isfile(wav):
                    continue
                try:
                    with open(fpath, "r", encoding="utf-8") as f:
                        meta = json.load(f)
                    samples.append(
                        {
                            "category": category,
                            "label": meta.get("label"),
                            "utc_start": meta.get("utc_start"),
                            "file_name": meta.get("file_name", fname.replace(".json", "")),
                            "title": meta.get("title", meta.get("mode", "Unknown")),
                            "frequency": meta.get("center_frequency_hz"),
                            "receiver": meta.get("receiver"),
                            "date": meta.get("date"),
                            "notes": meta.get("notes"),
                        }
                    )
                except Exception:
                    continue
    return samples


@app.get("/api/audit/{case_id}")
def get_case_audit(case_id: str) -> list[dict[str, Any]]:
    """Retrieve the immutable audit trail for a specific case."""
    return read_audit_log(case_id, results_dir=_data("results"))


@app.post("/api/files")
async def upload_file(
    request: Request,
    filename: str | None = None,
    case_id: str = "default_case",
    analyst: str = "Analyst",
) -> dict[str, Any]:
    """
    Ingest recording safely:
    - Enforces 500 MB size limit
    - Generates random server-side filename (prevents directory traversal)
    - Computes intake SHA-256 before any disk write
    - Writes immutable intake record to audit log
    """
    max_bytes = config.get("server", {}).get("upload_max_bytes", 524288000)
    allowed_exts = config.get("server", {}).get("allowed_extensions", [".iq", ".wav"])

    # Determine filename from query, header, or default
    orig_name = filename or request.headers.get("x-filename", "recording.iq")
    _, ext = os.path.splitext(orig_name.lower())
    if ext not in allowed_exts:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file extension '{ext}'. Allowed: {', '.join(allowed_exts)}",
        )

    # Read and buffer securely in chunks
    hasher = hashlib.sha256()
    total_bytes = 0
    chunks = []

    async for chunk in request.stream():
        total_bytes += len(chunk)
        if total_bytes > max_bytes:
            raise HTTPException(
                status_code=413,
                detail=f"File exceeds maximum allowed size of {max_bytes // (1024*1024)} MB",
            )
        hasher.update(chunk)
        chunks.append(chunk)

    file_sha256 = hasher.hexdigest()

    # Generate random server-side filename (Security: never use user-supplied filename in path)
    server_filename = f"{uuid.uuid4().hex}{ext}"
    os.makedirs(_data("uploads"), exist_ok=True)
    storage_path = os.path.join(_data("uploads"), server_filename)

    with open(storage_path, "wb") as f:
        for chunk in chunks:
            f.write(chunk)

    # Record intake in audit log
    log_intake(
        case_id=case_id,
        file_sha256=file_sha256,
        file_name=orig_name,
        file_size=total_bytes,
        analyst=analyst,
        results_dir=_data("results"),
    )

    return {
        "file_id": server_filename,
        "original_name": orig_name,
        "sha256": file_sha256,
        "file_size": total_bytes,
        "case_id": case_id,
    }
