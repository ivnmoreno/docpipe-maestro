import os
import subprocess
import sys
import threading
from pathlib import Path

import pytest


def test_exclusive(workspace: Path) -> None:
    from docpipe_maestro_demo.operations import instance
    from docpipe_maestro_demo.storage import reserve, verify

    root = workspace / "runtime"
    with instance(root):
        reserve(root)
        assert verify(root) == "empty"
        result = subprocess.run(
            [
                sys.executable,
                "-I",
                "-c",
                "from docpipe_maestro_demo.operations import instance; from pathlib import Path; instance(Path('runtime').absolute()).__enter__()",
            ],
            capture_output=True,
        )
        assert result.returncode and b"BlockingIOError" in result.stderr
        with pytest.raises(BlockingIOError), instance(root):
            pass
    with instance(root):
        reserve(root)
        (root / "store" / "unexpected").touch()
        with pytest.raises(ValueError):
            verify(root)
        (root / "owner.json").write_text("{}")
        with pytest.raises(ValueError):
            verify(root)


@pytest.mark.parametrize("kind", ["mode", "unowned", "link", "parent", "hard"])
def test_foreign(workspace: Path, kind: str) -> None:
    from docpipe_maestro_demo.operations import instance

    root = workspace / "runtime"
    root.mkdir(mode=0o700)
    if kind == "mode":
        root.chmod(0o755)
    if kind == "unowned":
        (root / "store").mkdir()
    if kind == "link":
        (root / "instance.lock").symlink_to(workspace / ".env")
    if kind == "hard":
        os.link(workspace.parent / ".env", root / "instance.lock")
    if kind == "parent":
        (workspace / "alias").symlink_to(workspace)
        root = workspace / "alias" / "runtime"
    with pytest.raises((ValueError, OSError)), instance(root):
        pass


def test_overlap() -> None:
    from docpipe_maestro_demo.errors import Failure
    from docpipe_maestro_demo.operations import Gate

    gate = Gate()
    started = threading.Event()
    release = threading.Event()

    def work() -> None:
        with gate.enter():
            started.set()
            release.wait(5)

    thread = threading.Thread(target=work)
    thread.start()
    assert started.wait(3)
    with pytest.raises(Failure, match="busy"), gate.enter():
        pass
    release.set()
    thread.join()
    with gate.enter():
        pass


def test_denial(workspace: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from docpipe_maestro_demo import config, storage
    from docpipe_maestro_demo.operations import instance

    assert not config.TRANSPORT_VERIFIED
    with instance(workspace / "runtime") as root:
        monkeypatch.setattr(storage, "LOCK", "unverified")
        with pytest.raises(ValueError):
            storage.verify(root)
