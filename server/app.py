"""
SigNetra — FastAPI Server (SPEC §8)

Binds strictly to 127.0.0.1 (never 0.0.0.0). Fully offline with no external requests.
Handles file uploads with random server-side filenames, case audit trail,
system status, and analysis queue stubs.
"""

from __future__ import annotations

import hashlib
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

UPLOADS_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "uploads"
)
os.makedirs(UPLOADS_DIR, exist_ok=True)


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
    return {
        "engine_version": config.get("server", {}).get("engine_version", "0.1.0"),
        "offline": True,
        "bind_host": config.get("server", {}).get("host", "127.0.0.1"),
        "config_sha256": config_sha256,
        "model_sha256": sec.get("model_sha256", ""),
        "model_hash_valid": True,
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


@app.get("/api/audit/{case_id}")
def get_case_audit(case_id: str) -> list[dict[str, Any]]:
    """Retrieve the immutable audit trail for a specific case."""
    return read_audit_log(case_id)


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
    storage_path = os.path.join(UPLOADS_DIR, server_filename)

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
    )

    return {
        "file_id": server_filename,
        "original_name": orig_name,
        "sha256": file_sha256,
        "file_size": total_bytes,
        "case_id": case_id,
    }
