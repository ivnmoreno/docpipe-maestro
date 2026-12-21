import os
import socket
import subprocess
import sys
from pathlib import Path

import pytest

from tests.conftest import CANARY
from tests.support.loopback import DEMO, TARGETS, Server


def test_port() -> None:
    from docpipe_maestro_demo.__main__ import verify_project

    verify_project()
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 8766))
        sock.listen()
        for args in [
            [],
            ["--port", "11434"],
            ["--port", "65536"],
            ["--port", "-1"],
            ["--host", "localhost"],
        ]:
            p = subprocess.run(
                [sys.executable, "-I", "-m", "docpipe_maestro_demo", *args],
                capture_output=True,
                timeout=10,
            )
            assert (
                p.returncode
                and CANARY.encode() not in p.stderr
                and b"Traceback" not in p.stderr
            )
            if not args:
                assert b"occupied" in p.stderr


def test_probe(provider: Server) -> None:
    from docpipe_maestro_demo.preflight import probe

    assert probe() == ("reachable", "present", "present")
    provider.models = ["llama3.2:other", "nomic-embed-text"]
    assert probe() == ("reachable", "present", "missing")
    provider.models = ["llama3.2", "llama3.2:latest"]
    assert probe()[0] == "invalid"
    provider.inventory = []
    assert probe()[0] == "invalid"
    for target in TARGETS.values():
        provider.redirect = (307, target)
        assert probe()[0] == "invalid"
    assert all(e[1] == "/api/tags" for e in provider.events)
    provider.redirect = None
    provider.delay = 3
    assert probe()[0] == "unavailable"


def test_missing() -> None:
    from docpipe_maestro_demo.preflight import probe

    assert probe()[0] == "unavailable"


def test_project(monkeypatch: pytest.MonkeyPatch) -> None:
    from docpipe_maestro_demo import __main__, app

    assert __main__.port_number(["--port", "8877"]) == 8877
    assert __main__.port_number([]) == 8766
    monkeypatch.setattr(sys, "prefix", str(DEMO))
    with pytest.raises(ValueError):
        __main__.verify_project()
    monkeypatch.setattr(sys, "prefix", str(DEMO / ".venv"))
    monkeypatch.setattr(__main__, "find_spec", lambda _: None)
    with pytest.raises(ValueError):
        __main__.verify_project()
    monkeypatch.setattr(subprocess, "check_output", lambda *a, **kw: "dirty")
    assert app.identity().dirty

    def missing(*args: object, **kwargs: object) -> None:
        raise OSError

    monkeypatch.setattr(subprocess, "check_output", missing)
    assert app.identity().revision is None


def test_policy(monkeypatch: pytest.MonkeyPatch) -> None:
    from docpipe_maestro_demo import config

    monkeypatch.setattr(
        os,
        "environ",
        {"OLLAMA_HOST": "http://127.0.0.1:1234", "HTTPS_PROXY": "synthetic"},
    )
    assert not config.prepare() and os.environ["OLLAMA_HOST"] == config.BASE
    assert "HTTPS_PROXY" not in os.environ


def test_launch_in_process(workspace: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import logging

    import uvicorn

    from docpipe_maestro_demo import __main__, config
    from docpipe_maestro_demo.operations import instance

    observed = []

    def startup(server: uvicorn.Server, sockets: list[socket.socket]) -> None:
        observed.append(sockets[0].getsockname())
        assert not server.config.proxy_headers
        assert not os.listdir(".")

    monkeypatch.setattr(uvicorn.Server, "run", startup)
    monkeypatch.setattr(__main__, "instance", lambda _: instance(workspace / "runtime"))
    monkeypatch.setattr(sys, "argv", ["studio", "--port", "8877"])
    monkeypatch.setattr(os, "environ", dict(os.environ))
    monkeypatch.setenv("OLLAMA_HOST", "http://127.0.0.1:1234")
    level = logging.root.manager.disable
    try:
        __main__.main()
    finally:
        logging.disable(level)
    assert observed == [(config.HOST, 8877)]


@pytest.mark.parametrize(
    "entries",
    [
        None,
        [None],
        [{"name": " "}],
        [{"name": "llama3.2", "remote_host": "invalid"}],
        [{"name": "nomic-embed-text", "model": "different"}],
    ],
)
def test_invalid_tags(entries: object) -> None:
    from docpipe_maestro_demo.preflight import models

    with pytest.raises(ValueError):
        models({"models": entries})
