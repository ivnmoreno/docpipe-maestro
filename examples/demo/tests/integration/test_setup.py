import os
import shutil
from pathlib import Path

import pytest

from tests.support.loopback import Server


@pytest.mark.parametrize("kind", ["same-size", "missing", "extra", "link"])
def test_inventory(workspace: Path, kind: str) -> None:
    from docpipe_maestro_demo.errors import Failure
    from docpipe_maestro_demo.setup import stage, validate_stage

    with stage(workspace) as folder:
        f = next(folder.iterdir())
        s = f.stat()
        if kind == "missing":
            f.unlink()
        if kind == "extra":
            (folder / "notes").touch()
        if kind == "link":
            f.unlink()
            f.symlink_to(workspace / ".env")
        if kind == "same-size":
            f.write_bytes(b"x" * s.st_size)
            os.utime(f, (s.st_atime, s.st_mtime))
        with pytest.raises(Failure):
            validate_stage(folder)


def test_restart(workspace: Path, controlled: Server) -> None:
    from docpipe_maestro_demo.engine import status
    from docpipe_maestro_demo.errors import Failure
    from docpipe_maestro_demo.operations import instance
    from docpipe_maestro_demo.setup import initialize

    with instance(workspace / "runtime") as root:
        first = initialize(root)
    with instance(workspace / "runtime") as root:
        assert status(root)[1].model_dump() == first["status"]
        (root / "store/lexical/demo_policy.db").unlink()
        with pytest.raises(Failure):
            initialize(root)


def test_partial(
    workspace: Path, controlled: Server, monkeypatch: pytest.MonkeyPatch
) -> None:
    import docpipe_maestro as dp

    from docpipe_maestro_demo import config, engine, setup
    from docpipe_maestro_demo.operations import instance

    def interrupt(folder: Path, root: Path) -> dp.IngestResult:
        subset = workspace / "subset"
        subset.mkdir()
        shutil.copy(next(folder.iterdir()), subset)
        dp.ingest(
            subset,
            persist_dir=root / "store",
            collection=config.COLLECTION,
            profile="POLICY",
            embed_model=config.EMBED,
            local_only=True,
        )
        raise dp.DocpipeError("synthetic interruption")

    with instance(workspace / "runtime") as root:
        with monkeypatch.context() as patch:
            patch.setattr(setup, "ingest", interrupt)
            with pytest.raises(dp.DocpipeError):
                setup.initialize(root)
        assert engine.status(root)[0] == "partial"
        assert len(setup.initialize(root)["ingest"]["ingested"]) == 4
