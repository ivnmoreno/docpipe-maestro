from pathlib import Path

import pytest
from starlette.testclient import TestClient

from tests.conftest import CANARY, ORIGIN, validate
from tests.support.loopback import Server


def test_peer(client: TestClient) -> None:
    other = TestClient(client.app, base_url=ORIGIN, client=("192.0.2.1", 1001))
    assert other.get("/", headers={"x-forwarded-for": "127.0.0.1"}).status_code == 403
    for headers in [
        [("host", "hostile"), ("x-forwarded-host", "127.0.0.1:8766")],
        [("origin", ORIGIN), ("origin", ORIGIN)],
        [("Sec-Fetch-Site", "cross-site")],
    ]:
        assert client.get("/api/v1/health", headers=headers).status_code == 403


def test_inputs(
    client: TestClient,
    caplog: pytest.LogCaptureFixture,
    capsys: pytest.CaptureFixture[str],
) -> None:
    path = "/api/v1/setup"
    for size, code in [(16384, 403), (16385, 413)]:
        for chunked in (False, True):
            body = b"{}" + b" " * (size - 2)
            r = client.post(
                path,
                content=iter([body[:60], body[60:]]) if chunked else body,
                headers={"content-type": "application/json; charset=utf-8"},
            )
            assert r.status_code == code
            validate(r)
    for payload in [
        b"\xff",
        b'{"x":0,"x":1}',
        b"{}{}",
        b"null",
        b"1e500",
        b'{"x":"\\ud800"}',
        CANARY.encode(),
    ]:
        assert (
            validate(
                client.post(
                    path, content=payload, headers={"content-type": "application/json"}
                )
            )["error"]["code"]
            == "invalid_request"
        )
    assert client.post(path, content="{}").status_code == 415
    assert client.get("/?x").status_code == 422
    assert client.request("GET", "/", content="bad").status_code == 422
    assert CANARY not in caplog.text + str(capsys.readouterr())


def test_drift(workspace: Path, client: TestClient, controlled: Server) -> None:
    assert client.post("/api/v1/setup", json={}).status_code == 200
    root = workspace / "runtime"
    for name in [
        "chroma.sqlite3",
        "lexical/demo_policy.db",
        "manifests/demo_policy.json",
    ]:
        file = root / "store" / name
        raw = file.read_bytes()
        for index in [0, 27, 12294, -1] if name == "chroma.sqlite3" else [0]:
            data = bytearray(raw)
            data[index] ^= 1
            file.write_bytes(data)
            assert client.get("/api/v1/collection").status_code == 409
            file.write_bytes(raw)
        saved = file.with_suffix(".old")
        file.rename(saved)
        file.symlink_to(workspace.parent / ".env")
        assert client.get("/api/v1/collection").status_code == 409
        file.unlink()
        saved.rename(file)
    (root / "stage-abandoned").mkdir()
    assert client.get("/api/v1/collection").status_code == 409
