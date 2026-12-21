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
    for wrong in ("qwen3.5", "qwen3.5:2b", "qwen3.5:latest", "qwen3.5:4b:latest"):
        provider.models = [wrong, "nomic-embed-text"]
        assert probe() == ("reachable", "present", "missing")
    provider.models = ["qwen3.5:4b", "nomic-embed-text:latest"]
    assert probe() == ("reachable", "present", "present")
    provider.models = ["qwen3.5:4b", "qwen3.5:4b"]
    assert probe()[0] == "invalid"
    provider.models = ["nomic-embed-text", "nomic-embed-text:latest"]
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
    monkeypatch.setattr(config, "_startup_valid", None)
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
    monkeypatch.setattr(config, "_startup_valid", None)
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
        [{"name": "qwen3.5:4b", "remote_host": "invalid"}],
        [{"name": "nomic-embed-text", "model": "different"}],
    ],
)
def test_invalid_tags(entries: object) -> None:
    from docpipe_maestro_demo.preflight import models

    with pytest.raises(ValueError):
        models({"models": entries})


@pytest.mark.parametrize("key", ["OLLAMA_HOST", "OLLAMA_API_BASE"])
def test_rejected_endpoint_stays_blocked(
    key: str, monkeypatch: pytest.MonkeyPatch, provider: Server
) -> None:
    from docpipe_maestro_demo import config, preflight
    from docpipe_maestro_demo.errors import Failure

    monkeypatch.setattr(os, "environ", {key: "http://127.0.0.1:11435"})
    monkeypatch.setattr(config, "_startup_valid", None)
    assert not config.prepare()
    # Sanitizing the process must not erase the first verdict.
    assert not config.prepare()
    with pytest.raises(RuntimeError):
        config.install_transport()
    monkeypatch.setattr(config, "build_approved", lambda: True)
    assert preflight.readiness() == ("blocked", "unknown", "unknown")
    with pytest.raises(Failure, match="locality_blocked"):
        preflight.require_embedding()
    assert not provider.events


def test_no_report_or_environment_authority(
    monkeypatch: pytest.MonkeyPatch, workspace: Path
) -> None:
    from docpipe_maestro_demo import config, preflight

    monkeypatch.setattr(config, "_startup_valid", None)
    monkeypatch.setattr(os, "environ", {"TRANSPORT_VERIFIED": "true", "G1": "pass"})
    (workspace / "transport.json").write_text('{"decision":"pass"}')
    assert config.prepare()
    assert not config.build_approved()
    assert preflight.readiness()[0] == "blocked"


@pytest.mark.parametrize("approved", [False, True])
@pytest.mark.parametrize("error", [RuntimeError, ImportError, OSError])
def test_transport_startup_failure(
    workspace: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    provider: Server,
    approved: bool,
    error: type[Exception],
) -> None:
    import logging

    import uvicorn

    from docpipe_maestro_demo import __main__, config, preflight
    from docpipe_maestro_demo.operations import instance

    root = workspace / "runtime"
    started = []

    def fail() -> None:
        assert Path.cwd() == root / "work"
        raise error(CANARY)

    def serve(server: uvicorn.Server, sockets: list[socket.socket]) -> None:
        started.append(sockets[0].getsockname())
        assert preflight.readiness()[0] == "blocked"

    monkeypatch.setattr(uvicorn.Server, "run", serve)
    monkeypatch.setattr(__main__, "instance", lambda _: instance(root))
    monkeypatch.setattr(sys, "argv", ["studio"])
    monkeypatch.setattr(os, "environ", dict(os.environ))
    monkeypatch.delenv("OLLAMA_HOST", raising=False)
    monkeypatch.delenv("OLLAMA_API_BASE", raising=False)
    monkeypatch.setattr(config, "_startup_valid", None)
    monkeypatch.setattr(config, "install_transport", fail)
    monkeypatch.setattr(config, "build_approved", lambda: approved)
    level = logging.root.manager.disable
    mask = os.umask(0o077)
    try:
        if approved:
            with pytest.raises(SystemExit, match="Studio startup failed") as stopped:
                __main__.main()
            assert CANARY not in str(stopped.value) and not started
        else:
            __main__.main()
            assert started == [(config.HOST, 8766)]
    finally:
        logging.disable(level)
        os.umask(mask)
    out, err = capsys.readouterr()
    assert CANARY not in out + err and not provider.events
    assert ("Unverified installation" in err) == (not approved)
    with instance(root):
        pass


@pytest.mark.parametrize("drift", ["preloaded", "lock", "litellm", "httpx", "httpcore"])
def test_transport_rejects_drift(monkeypatch: pytest.MonkeyPatch, drift: str) -> None:
    from types import ModuleType

    from docpipe_maestro_demo import config

    monkeypatch.setattr(config, "_startup_valid", True)
    monkeypatch.delitem(sys.modules, "litellm", raising=False)
    if drift == "preloaded":
        monkeypatch.setitem(sys.modules, "litellm", ModuleType("litellm"))
    elif drift == "lock":
        monkeypatch.setattr(config, "PROBE_LOCK", "changed")
    else:
        from importlib.metadata import version as original

        monkeypatch.setattr(
            config, "version", lambda k: "0" if k == drift else original(k)
        )
    before = sys.meta_path.copy()
    with pytest.raises(RuntimeError, match="Unverified"):
        config.install_transport()
    assert sys.meta_path == before


@pytest.mark.parametrize(
    "source", ["force_ipv4 = True", "module_level_client = object()", ""]
)
def test_first_import_policy(
    source: str, workspace: Path, monkeypatch: pytest.MonkeyPatch, provider: Server
) -> None:
    from importlib.util import module_from_spec

    import httpx

    from docpipe_maestro_demo import config

    # Load a disposable source fixture through the real finder. The separate
    # native-traced matrix exercises installed LiteLLM in fresh interpreters.
    monkeypatch.setattr(sys, "meta_path", sys.meta_path.copy())
    monkeypatch.delitem(sys.modules, "litellm", raising=False)
    monkeypatch.setattr(config, "_startup_valid", True)
    seen = config.install_transport()
    finder = sys.meta_path[0]
    assert finder.find_spec("unrelated", None) is None
    with pytest.raises(ImportError, match="Expected installed"):
        finder.find_spec("litellm", [str(workspace / "missing")])
    (workspace / "litellm.py").write_text(source)
    spec = finder.find_spec("litellm", [str(workspace)])
    assert spec and spec.loader
    module = module_from_spec(spec)
    if source:
        with pytest.raises(ImportError, match="Unexpected LiteLLM"):
            spec.loader.exec_module(module)
        assert not provider.events and "sync_transport" not in vars(module)
        return
    spec.loader.exec_module(module)
    assert finder not in sys.meta_path
    with httpx.Client(
        transport=vars(module)["sync_transport"], follow_redirects=True
    ) as client:
        url = config.BASE + "/api/embed"
        with pytest.raises(httpx.UnsupportedProtocol):
            client.post(url, headers={"Authorization": CANARY})
        assert not provider.events
        assert client.post(url, json={"input": ["test"]}).status_code == 200
        provider.redirect = (307, TARGETS["port"])
        with pytest.raises(httpx.RemoteProtocolError, match="Redirect denied"):
            client.post(url)
    assert list(seen) == [("denied", 0), ("/api/embed", 200), ("/api/embed", 307)]
    assert provider.events == [(11434, "/api/embed", 200), (11434, "/api/embed", 307)]
