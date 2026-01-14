import json
import types
import importlib

from src import leaderboard_client as client


class DummyResponse:
    def __init__(self, ok=True, status_code=200, payload=None):
        self.ok = ok
        self.status_code = status_code
        self._payload = payload or []

    def json(self):
        return self._payload


class DummyRequests:
    def __init__(self):
        self.last_post = None
        self.last_get = None

    def post(self, url, json=None, timeout=None):
        self.last_post = (url, json, timeout)
        return DummyResponse(ok=True, status_code=201)

    def get(self, url, timeout=None):
        self.last_get = (url, timeout)
        return DummyResponse(ok=True, payload=[{'name': 'Alice', 'score': 10000}])


def test_submit_score_monkeypatch(monkeypatch):
    dr = DummyRequests()
    monkeypatch.setitem(client.__dict__, '_requests_available', lambda: dr)
    assert client.submit_score('Bob', 123, 'normal') is True
    assert dr.last_post is not None


def test_get_top(monkeypatch):
    dr = DummyRequests()
    monkeypatch.setitem(client.__dict__, '_requests_available', lambda: dr)
    res = client.get_top('global', limit=5)
    assert isinstance(res, list)
    assert res[0]['name'] == 'Alice'
