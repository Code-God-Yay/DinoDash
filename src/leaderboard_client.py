"""Simple leaderboard client used by desktop game and scripts.
Provides `submit_score(name, score, mode)` and `get_top(mode, limit)` helpers.
Falls back gracefully if `requests` is not installed.
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional

API_BASE = os.getenv("LEADERBOARD_API_BASE", "http://localhost:8000/api")
SUBMIT_PATH = os.getenv("LEADERBOARD_SUBMIT_PATH", "/leaderboard/submit")
GET_TOP_PATH = os.getenv("LEADERBOARD_GET_PATH", "/leaderboard")


def _requests_available():
    try:
        import requests  # type: ignore

        return requests
    except Exception:
        return None


def submit_score(name: str, score: int, mode: str = "normal") -> bool:
    requests = _requests_available()
    if not requests:
        return False
    url = API_BASE.rstrip("/") + SUBMIT_PATH
    payload = {"name": name, "score": score, "mode": mode}
    try:
        r = requests.post(url, json=payload, timeout=5)
        return r.status_code in (200, 201)
    except Exception:
        return False


def get_top(mode: str = "global", limit: int = 10) -> List[Dict[str, Any]]:
    requests = _requests_available()
    if not requests:
        return []
    url = API_BASE.rstrip("/") + GET_TOP_PATH.rstrip("/") + f"/{mode}?limit={limit}"
    try:
        r = requests.get(url, timeout=5)
        if r.ok:
            return r.json()
        return []
    except Exception:
        return []
