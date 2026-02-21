from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from src.intelix_assignment.client import IntelixClient
from src.intelix_assignment.config import IntelixConfig


class FakeResp:
    def __init__(self, status_code: int, payload: dict[str, Any] | None = None, text: str = ""):
        self.status_code = status_code
        self._payload = payload or {}
        self.text = text or json.dumps(self._payload)

    def json(self):
        return self._payload


class FakeSession:
    def __init__(self):
        self.post_calls = 0
        self.get_calls = 0

    def post(self, *args, **kwargs):
        # token call first in client.login()
        # then submit call for static analysis
        self.post_calls += 1
        if "oauth2/token" in args[0]:
            return FakeResp(200, {"access_token": "TOKEN"})
        # Submit returns 202 with jobId
        return FakeResp(202, {"jobId": "abc123"})

    def get(self, *args, **kwargs):
        self.get_calls += 1
        # first poll -> 202, second poll -> 200
        if self.get_calls == 1:
            return FakeResp(202, {"status": "processing"})
        return FakeResp(200, {"final": True, "jobId": "abc123"})


def test_submit_static_file_polls(tmp_path: Path, monkeypatch):
    # Avoid sleeping in tests
    monkeypatch.setenv("INTELIX_CREDENTIALS", "ZHVtbXk6ZHVtbXk=")  # dummy base64
    monkeypatch.setattr("time.sleep", lambda _: None)

    cfg = IntelixConfig(region="de", poll_interval_seconds=0, max_poll_seconds=10)
    client = IntelixClient(cfg, session=FakeSession())

    # create dummy file
    f = tmp_path / "x.bin"
    f.write_bytes(b"hi")

    report = client.submit_static_file(f)
    assert report["final"] is True
    assert report["jobId"] == "abc123"
