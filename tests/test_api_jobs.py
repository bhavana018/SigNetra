"""API: upload -> analyze -> job progress -> result + plots; traversal refused."""
import io
import time

import numpy as np
from fastapi.testclient import TestClient

from scripts.verify_rtty_synth import generate_rtty_iq, write_iq_wav
from server.app import app


def test_upload_analyze_result(tmp_path):
    i, q, fs, _ = generate_rtty_iq("RYRYRYRYRYRYRYRY", baud=50.0, shift=450.0, fs=12000)
    fn = tmp_path / "synth_api.wav"
    write_iq_wav(str(fn), list(np.array(i) * 0.5), list(np.array(q) * 0.5), fs)
    c = TestClient(app)
    up = c.post("/api/files", params={"filename": "../../evil.wav", "case_id": "pytest_case"},
                content=fn.read_bytes())
    assert up.status_code == 200
    info = up.json()
    assert "/" not in info["file_id"] and ".." not in info["file_id"]
    job = c.post(f"/api/analyze/{info['file_id']}", params={"case_id": "pytest_case", "name": "synth_api.wav"}).json()
    for _ in range(100):
        st = c.get(f"/api/jobs/{job['job_id']}").json()
        if st["status"] in ("done", "error"):
            break
        time.sleep(0.1)
    assert st["status"] == "done", st
    assert "path" not in st
    res = c.get(f"/api/results/{job['job_id']}").json()
    s = res["signals"][0]
    assert s["verification"]["tier"] == "SOFT" and s["verification"]["passed"]
    assert s["text"] == "RYRYRYRYRYRYRYRY"
    plots = c.get(f"/api/results/{job['job_id']}/plots").json()
    assert plots["waterfall"]["rows"] and plots["steps"]
    assert c.post("/api/analyze/..%2Fsecret").status_code in (400, 404)
    assert c.get("/api/results/..%2Fx").status_code in (400, 404)
