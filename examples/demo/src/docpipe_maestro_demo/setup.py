"""Phase 1. Only a confirmed empty-object POST reaches initialize."""

import os
import stat
from collections.abc import Iterator
from contextlib import ExitStack, contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import docpipe_maestro as dp

from . import config, engine, preflight, storage
from .errors import Failure
from .fixtures import INVENTORY
from .schemas import Ingest


def verified(path: Path, expected: str) -> tuple[bytes, int]:
    with ExitStack() as stack:

        def opened(name: str, flags: int, parent: int | None = None) -> int:
            fd = os.open(name, flags | os.O_NOFOLLOW, dir_fd=parent)
            stack.callback(os.close, fd)
            return fd

        folder = opened("/", os.O_DIRECTORY)
        for part in path.parts[1:-1]:
            folder = opened(part, os.O_DIRECTORY, folder)
        fd = opened(path.name, os.O_RDONLY | os.O_NONBLOCK, folder)
        s = os.fstat(fd)
        if not stat.S_ISREG(s.st_mode) or s.st_nlink != 1:
            raise Failure("sample_invalid")
        with os.fdopen(fd, "rb", closefd=False) as file:
            data = file.read(1048576)
        if s.st_size != len(data) or storage.digest(data) != expected:
            raise Failure("sample_invalid")
        return data, s.st_mtime_ns


def validate_stage(folder: Path) -> None:
    try:
        if set(os.listdir(folder)) != set(engine.HASHES):
            raise Failure("sample_invalid")
        for name, value in engine.HASHES.items():
            verified(folder / name, value)
    except OSError as exc:
        raise Failure("sample_invalid") from exc


@contextmanager
def stage(root: Path) -> Iterator[Path]:
    with TemporaryDirectory(dir=root, prefix="stage-") as name:
        folder = Path(name)
        try:
            for src, value in INVENTORY.items():
                data, mtime = verified(config.ROOT / "tests/fixtures" / src, value)
                dest = folder / Path(src).name
                with dest.open("xb") as file:
                    file.write(data)
                os.utime(dest, ns=(mtime, mtime), follow_symlinks=False)
        except OSError as exc:
            raise Failure("sample_invalid") from exc
        validate_stage(folder)
        yield folder


def ingest(folder: Path, root: Path) -> dp.IngestResult:
    validate_stage(folder)
    return dp.ingest(
        folder,
        profile="POLICY",
        persist_dir=root / "store",
        collection=config.COLLECTION,
        embed_model=config.EMBED,
        local_only=True,
        force=False,
    )


def initialize(root: Path) -> dict[str, Any]:
    preflight.require_embedding()
    _, prior, _ = engine.status(root)
    storage.begin(root)
    try:
        with stage(root) as folder:
            call = ingest(folder, root)
    finally:
        phase, status, _ = engine.read(root)
        engine.require(all(source in status.sources for source in prior.sources))
        storage.commit(root, phase)
    engine.require(phase == "ready")
    summary = Ingest.model_validate(call, from_attributes=True)
    names = summary.ingested + summary.skipped
    engine.require(
        sorted(names) == sorted(engine.HASHES)
        and sorted(summary.skipped) == [s.source for s in prior.sources]
    )
    engine.require(
        summary.chunks_written == status.total_children - prior.total_children
        and summary.parents_written == status.total_parents - prior.total_parents
    )
    return dict(ingest=summary.model_dump(), status=status.model_dump())
