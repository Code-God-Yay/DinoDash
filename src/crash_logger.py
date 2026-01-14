"""Simple crash logger for Python apps in this repo.
Writes JSON crash reports to logs/crashes/YYYYMMDD-HHMMSS-<pid>.json
Provides a sys.excepthook-compatible handler and a helper function for tests.
"""

from __future__ import annotations

import json
import os
import sys
import time
import traceback
from typing import Any, Tuple

LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs", "crashes")


def _ensure_dir():
    os.makedirs(LOG_DIR, exist_ok=True)


def _format_exception(exc_info: Tuple[type, BaseException, Any]) -> dict:
    exc_type, exc_value, exc_tb = exc_info
    tb = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
    return {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime()),
        "pid": os.getpid(),
        "type": getattr(exc_type, "__name__", str(exc_type)),
        "message": str(exc_value),
        "traceback": tb,
        "argv": sys.argv,
    }


def log_exception(exc_info: Tuple[type, BaseException, Any]) -> str:
    """Write an exception report and return the file path."""
    _ensure_dir()
    payload = _format_exception(exc_info)
    filename = time.strftime("%Y%m%d-%H%M%S", time.gmtime()) + f"-{payload['pid']}.json"
    path = os.path.join(LOG_DIR, filename)
    try:
        with open(path, "w") as f:
            json.dump(payload, f, indent=2)
    except Exception:
        # best-effort; do not crash
        path = ""
    return path


def handle_exception(exc_type, exc_value, exc_tb):
    """sys.excepthook-compatible handler."""
    try:
        p = log_exception((exc_type, exc_value, exc_tb))
        print(f"✅ Crash logged to {p}", file=sys.stderr)
    except Exception:
        # fallback to printing
        traceback.print_exception(exc_type, exc_value, exc_tb)
        print("⚠️ Crash logging failed", file=sys.stderr)


if __name__ == "__main__":
    # simple smoke test when run directly
    try:
        raise RuntimeError("crash logger test")
    except Exception:
        exc_info = sys.exc_info()
        if exc_info[0] is not None:
            p = log_exception(exc_info)  # type: ignore
            print("wrote", p)
