import socket
import threading
import time
from pathlib import Path

import httpx
import pytest

from tests.conftest import validate


def test_disconnect(
    live: str, monkeypatch: pytest.MonkeyPatch, workspace: Path
) -> None:
    from docpipe_maestro_demo import engine

    ready = threading.Event()
    release = threading.Event()
    returned = threading.Event()

    def slow(root: Path) -> None:
        ready.set()
        release.wait(30)
        returned.set()
        raise OSError

    receipt = workspace / "runtime/owner.json"
    initial = receipt.read_bytes()
    with httpx.Client(base_url=live, headers={"Origin": live}, trust_env=False) as c:
        with monkeypatch.context() as patch:
            patch.setattr(engine, "status", slow)
            with socket.create_connection(
                ("127.0.0.1", int(live.split(":")[-1]))
            ) as sock:
                sock.sendall(
                    f"GET /api/v1/collection HTTP/1.1\r\nHost: {live[7:]}\r\n\r\n".encode()
                )
                assert ready.wait(2)
            try:
                assert validate(c.get("/api/v1/health"))["outcome"] == "health"
                assert c.get("/").status_code == 200
                for path in ["setup", "retrieve", "ask", "preflight", "collection"]:
                    url = "/api/v1/" + path
                    response = (
                        c.get(url)
                        if path in ("preflight", "collection")
                        else c.post(
                            url, json={} if path == "setup" else {"question": "q"}
                        )
                    )
                    assert validate(response)["error"]["code"] == "busy"
            finally:
                release.set()
        # release only permits the worker to resume. Wait for actual return
        # and the outer operation's finally block before expecting readiness.
        assert returned.wait(3)
        deadline = time.monotonic() + 3
        while True:
            status = c.get("/api/v1/collection")
            if status.status_code == 200:
                break
            assert (
                status.status_code == 409 and status.json()["error"]["code"] == "busy"
            )
            assert time.monotonic() < deadline
            time.sleep(0.01)
        assert initial == receipt.read_bytes()


def test_process_restart(workspace: Path) -> None:
    """Launch the real entry point, redirecting only the test installation root."""
    import subprocess
    import sys

    code = """
import sys
from pathlib import Path
from docpipe_maestro_demo import __main__, operations
root=Path.cwd()/"test-runtime"
__main__.instance=lambda _:operations.instance(root)
__main__.main()
"""
    cmd = [sys.executable, "-I", "-c", code]
    for _ in range(2):
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            with httpx.Client(base_url="http://127.0.0.1:8766", trust_env=False) as c:
                for _attempt in range(200):
                    if proc.poll() is not None:
                        raise AssertionError(proc.communicate())
                    try:
                        if c.get("/api/v1/health").status_code == 200:
                            break
                    except httpx.ConnectError:
                        time.sleep(0.03)
                assert (
                    validate(c.get("/api/v1/collection"))["collection_state"] == "empty"
                )
                second = subprocess.run(
                    [*cmd, "--port", "8877"], capture_output=True, timeout=10
                )
                assert second.returncode and b"already running" in second.stderr
                assert validate(c.get("/api/v1/preflight"))["service"] == "blocked"
        finally:
            if proc.poll() is None:
                proc.terminate()
            _, stderr = proc.communicate(timeout=10)
        assert not stderr
