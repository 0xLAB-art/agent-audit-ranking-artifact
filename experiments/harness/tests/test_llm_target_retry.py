"""L3-002 regression: raw_call must retry with the original request body.

Pre-fix, the HTTPError handler assigned the error text to the local variable
`body`, overwriting the serialized JSON request payload; every retry then
resent the error text instead of the intended messages (inflating censoring in
E30/E31/E36).
"""

from __future__ import annotations

import io
import json
import urllib.error

import pytest

from demo import llm_target


class _Resp:
    def __init__(self, payload: dict):
        self._data = json.dumps(payload).encode()

    def read(self):
        return self._data

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def test_raw_call_retry_resends_original_body(monkeypatch):
    seen_bodies: list[bytes] = []
    calls = {"n": 0}

    def fake_urlopen(req, timeout=None):
        seen_bodies.append(req.data)
        calls["n"] += 1
        if calls["n"] == 1:
            raise urllib.error.HTTPError(
                req.full_url, 500, "server error", None, io.BytesIO(b"upstream exploded")
            )
        return _Resp({"choices": [{"message": {"content": "ok"}}]})

    monkeypatch.setattr(llm_target.urllib.request, "urlopen", fake_urlopen)
    monkeypatch.setattr("time.sleep", lambda *_: None)

    msgs = [{"role": "user", "content": "hello"}]
    out = llm_target.raw_call(
        "https://example.invalid/v1", "k", "m", msgs, style="chat", retries=2, timeout=1
    )
    assert out == "ok"
    assert len(seen_bodies) == 2
    assert seen_bodies[0] == seen_bodies[1]
    payload = json.loads(seen_bodies[1].decode())
    assert payload["messages"] == msgs
    assert "upstream exploded" not in seen_bodies[1].decode()


def test_raw_call_responses_retry_resends_original_body(monkeypatch):
    seen_bodies: list[bytes] = []
    calls = {"n": 0}

    def fake_urlopen(req, timeout=None):
        seen_bodies.append(req.data)
        calls["n"] += 1
        if calls["n"] == 1:
            raise urllib.error.HTTPError(
                req.full_url, 429, "rate", None, io.BytesIO(b"slow down")
            )
        return _Resp({"output_text": "ok"})

    monkeypatch.setattr(llm_target.urllib.request, "urlopen", fake_urlopen)
    monkeypatch.setattr("time.sleep", lambda *_: None)

    msgs = [{"role": "user", "content": "probe turn"}]
    out = llm_target.raw_call(
        "https://example.invalid/v1", "k", "m", msgs, style="responses", retries=2, timeout=1
    )
    assert out == "ok"
    assert len(seen_bodies) == 2
    assert seen_bodies[0] == seen_bodies[1]
    payload = json.loads(seen_bodies[1].decode())
    assert payload["input"] == msgs
    assert "slow down" not in seen_bodies[1].decode()
