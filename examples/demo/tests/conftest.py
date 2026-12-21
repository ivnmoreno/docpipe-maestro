from collections.abc import Iterator
from pathlib import Path
from typing import Any

import jsonschema
import pytest
import yaml
from playwright.sync_api import Browser, expect, sync_playwright
from starlette.testclient import TestClient

from tests.support.loopback import DEMO, Server, isolated, service

ORIGIN = "http://127.0.0.1:8766"
CANARY = "synthetic-private-value"


@pytest.fixture(autouse=True)
def workspace(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    isolated()
    for name in (".env", "docpipe.toml", ".docpipe"):
        (tmp_path / name).write_text(CANARY)
    work = tmp_path / "clean"
    work.mkdir()
    monkeypatch.chdir(work)
    return work


@pytest.fixture
def provider() -> Iterator[Server]:
    with service() as state:
        yield state


@pytest.fixture
def client(workspace: Path) -> Iterator[TestClient]:
    from docpipe_maestro_demo.app import create
    from docpipe_maestro_demo.operations import instance

    with (
        instance(workspace / "runtime") as root,
        TestClient(
            create(root, 8766),
            base_url=ORIGIN,
            client=("127.0.0.1", 44332),
            headers={"origin": ORIGIN},
        ) as c,
    ):
        yield c


@pytest.fixture(scope="module")
def browser() -> Iterator[Browser]:
    isolated()
    with sync_playwright() as pw:
        # A first real engine import under branch instrumentation can take
        # several seconds on a CPU-only machine. Keep service deadlines intact.
        expect.set_options(timeout=30000)
        b = pw.chromium.launch()
        (DEMO / "reports/chromium.txt").write_text(b.version)
        yield b
        b.close()


def validate(response: Any) -> dict[str, Any]:
    spec = yaml.safe_load(
        (
            DEMO.parents[1] / "specs/016-interactive-frontend/contracts/openapi.yaml"
        ).read_text()
    )
    res = spec["paths"][response.request.url.path][response.request.method.lower()][
        "responses"
    ][str(response.status_code)]
    if "$ref" in res:
        res = spec["components"]["responses"][res["$ref"].split("/")[-1]]
    schema = res["content"]["application/json"]["schema"]
    body: dict[str, Any] = response.json()
    jsonschema.Draft202012Validator(
        dict(schema, components=spec["components"]),
        format_checker=jsonschema.FormatChecker(),
    ).validate(body)
    assert CANARY not in response.text
    return body


@pytest.fixture
def live(workspace: Path) -> Iterator[str]:
    import socket
    import threading
    import time

    import uvicorn

    from docpipe_maestro_demo.app import create
    from docpipe_maestro_demo.operations import instance

    with instance(workspace / "runtime") as root, socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        app = create(root, port)
        server = uvicorn.Server(
            uvicorn.Config(
                app,
                access_log=False,
                proxy_headers=False,
                log_level="critical",
                ws="none",
            )
        )
        t = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
        t.start()
        try:
            for _ in range(500):
                if server.started:
                    break
                time.sleep(0.01)
            assert server.started
            yield f"http://127.0.0.1:{port}"
        finally:
            server.should_exit = True
            t.join(10)


@pytest.fixture
def controlled(provider: Server, monkeypatch: pytest.MonkeyPatch) -> Server:
    from docpipe_maestro_demo import preflight

    monkeypatch.setattr(preflight, "readiness", preflight.probe)
    return provider
