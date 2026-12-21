"""Standard library bootstrap. Acquire the installation before importing dependencies."""

import fcntl
import os
import stat
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from threading import Lock


def private(path: Path, folder: bool = False) -> None:
    s = path.lstat()
    if (
        s.st_uid != os.getuid()
        or s.st_mode != ((stat.S_IFDIR | 0o700) if folder else (stat.S_IFREG | 0o600))
        or (not folder and s.st_nlink != 1)
    ):
        raise ValueError("private storage required")


def trusted(path: Path) -> None:
    if (
        not path.is_absolute()
        or path.resolve(strict=True) != path
        or any(x.is_symlink() for x in (path, *path.parents))
    ):
        raise ValueError("unsafe path")


@contextmanager
def instance(root: Path) -> Iterator[Path]:
    trusted(root.parent)
    root.mkdir(mode=0o700, exist_ok=True)
    private(root, True)
    trusted(root)
    folder = os.open(root, os.O_RDONLY | os.O_NOFOLLOW | os.O_DIRECTORY)
    try:
        flags = fcntl.LOCK_EX | fcntl.LOCK_NB
        fcntl.flock(folder, flags)
        lock = root / "instance.lock"
        existing = set(os.listdir(folder))
        if existing:
            private(lock)
            if "owner.json" not in existing:
                raise ValueError("unmarked storage")
        fd = os.open(
            lock,
            os.O_NOFOLLOW | os.O_RDWR | (0 if existing else os.O_CREAT | os.O_EXCL),
            0o600,
        )
        try:
            fcntl.flock(fd, flags)
            if not existing:
                from .storage import initialize

                initialize(root)
            private(root / "work", True)
            if any((root / "work").iterdir()):
                raise ValueError("untrusted work area")
            yield root
        finally:
            os.close(fd)
    finally:
        os.close(folder)


class Gate:
    def __init__(self) -> None:
        self.lock = Lock()
        self.stopping = False

    @contextmanager
    def enter(self) -> Iterator[None]:
        from .errors import Failure

        if not self.lock.acquire(False):
            raise Failure("busy")
        try:
            if self.stopping:
                raise Failure("busy")
            yield
        finally:
            self.lock.release()

    def drain(self) -> None:
        self.stopping = True
        with self.lock:
            pass
