import os

import pytest


@pytest.fixture(autouse=True)
def isolated_data_dir(tmp_path, monkeypatch):
    """Every test gets its own empty data directory, so tests never read or
    write the analyst's real data/ (results, uploads, gallery)."""
    d = tmp_path / "signetra_data"
    d.mkdir()
    monkeypatch.setenv("SIGNETRA_DATA_DIR", str(d))
    yield


@pytest.fixture(autouse=True)
def empty_job_queue():
    """The job queue lives in server memory; start every test with it empty."""
    import server.app as srv
    srv._JOBS.clear()
    yield
    srv._JOBS.clear()
