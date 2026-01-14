import json
import os
import sys
import tempfile

from src import crash_logger


def test_log_exception_writes_file(tmp_path, monkeypatch):
    # Temporarily point LOG_DIR to tmp path
    tmpdir = tmp_path / "crashes"
    monkeypatch.setattr(crash_logger, "LOG_DIR", str(tmpdir))
    # create fake exc_info
    try:
        raise ValueError("boom")
    except Exception:
        exc_info = sys.exc_info()
    path = crash_logger.log_exception(exc_info)
    assert path
    assert os.path.exists(path)
    with open(path, "r") as f:
        data = json.load(f)
    assert data["type"] in ("ValueError", "Exception")
    assert "boom" in data["message"]
    assert "traceback" in data
