"""G2. Inspect only isolated disposable copies, never the running Studio store."""

import hashlib
import json
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from importlib.metadata import version
from pathlib import Path
from typing import Any

import pytest

from docpipe_maestro_demo import config
from tests.support.loopback import BASE, DEMO, service


def digest(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def snapshot(store: Path) -> dict[str, Any]:
    import chromadb
    import docpipe_maestro as dp

    status = dp.status(collection=config.COLLECTION, persist_dir=store)
    files = {
        str(f.relative_to(store)): hashlib.sha256(f.read_bytes()).hexdigest()
        for f in store.rglob("*")
        if f.is_file()
    }
    with tempfile.TemporaryDirectory(dir=store.parent) as temp:
        copy = shutil.copytree(store, Path(temp) / "copy")
        con = sqlite3.connect(f"file:{copy}/lexical/demo_policy.db?mode=ro", uri=True)
        rows = con.execute("SELECT * FROM chunks_fts ORDER BY chunk_id").fetchall()
        con.close()
        db: Any = chromadb.PersistentClient(path=str(copy))
        assert db.count_collections() == 1
        data: Any = db.get_collection(config.COLLECTION).get(
            include=["documents", "embeddings", "metadatas"]
        )
        records = sorted(
            zip(
                data["ids"],
                data["documents"],
                data["embeddings"].tolist(),
                data["metadatas"],
                strict=True,
            )
        )
        db.close()
    raw = (store / "chroma.sqlite3").read_bytes()
    sql = sqlite3.connect(f"file:{store}/chroma.sqlite3?mode=ro", uri=True)
    assert sql.execute(
        "SELECT name FROM sqlite_master WHERE rootpage=4"
    ).fetchone() == ("acquire_write",)
    locks = sql.execute("SELECT * FROM acquire_write ORDER BY id").fetchall()
    sql.close()
    n = len(locks)
    assert locks == [(i, 1) for i in range(1, n + 1)]
    counter = int.from_bytes(raw[24:28], "big")
    assert raw[24:28] == raw[92:96]
    invariant = digest(
        [
            counter - n,
            raw[:24].hex(),
            raw[28:92].hex(),
            raw[96:12288].hex(),
            raw[16384:].hex(),
        ]
    )
    sources = {
        s.source: [s.doc_version, sorted(s.chunk_ids), sorted(s.parent_ids)]
        for s in status.sources
    }
    assert sorted(row[0] for row in rows) == sorted(
        i for s in status.sources for i in s.chunk_ids
    )
    assert [r[0] for r in records] == sorted(
        i for s in status.sources for i in s.chunk_ids + s.parent_ids
    )
    return dict(
        invariant=invariant,
        lock_rows=n,
        counter=counter,
        files=files,
        sources=sources,
        lexical=digest(rows),
        vectors_and_metadata=digest(records),
        counts=[status.total_sources, len(rows), len(records)],
    )


def test_store_lifecycle(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from tests.support.loopback import isolated

    isolated()
    monkeypatch.chdir(tmp_path)
    assert config.prepare()
    import chromadb
    import docpipe_maestro as dp

    store = tmp_path / "store"
    stage = tmp_path / "inputs"
    stage.mkdir()
    for i in range(5):
        (stage / f"sample{i}.md").write_text(
            f"# Policy {i}\n\n## Section 1\n\nClause 1.1 Synthetic leave rule {i}.\n\n## Section 2\n\nClause 2.1 Test exception {i}."
        )
    observations: dict[str, Any] = {}

    def capture(name: str) -> None:
        observations[name] = snapshot(store)

    with service() as server:
        for step in ["first", "repeat"]:
            result = dp.ingest(
                stage,
                profile="POLICY",
                persist_dir=store,
                collection=config.COLLECTION,
                local_only=True,
                embed_model=config.EMBED,
            )
            assert len(result.ingested if step == "first" else result.skipped) == 5
            capture(step)
        for i in range(2):
            client: Any = chromadb.PersistentClient(path=str(store))
            client.get_collection(config.COLLECTION)
            client.close()
            capture(f"idle{i}")
        for i in range(2):
            subprocess.run(
                [
                    sys.executable,
                    "-I",
                    "-c",
                    "from docpipe_maestro_demo.config import prepare; prepare(); import chromadb; db=chromadb.PersistentClient(path='store'); db.get_collection('demo_policy'); db.close()",
                ],
                check=True,
            )
            capture(f"fresh_idle{i}")
        assert (
            dp.status(collection=config.COLLECTION, persist_dir=store).total_sources
            == 5
        )
        capture("status")

        def search(method: str) -> list[dp.RetrievedChunk]:
            return dp.retrieve(
                "leave",
                collection=config.COLLECTION,
                persist_dir=store,
                local_only=True,
                embed_model=config.EMBED,
                searcher=method,
            )

        for method in ["default", "fts5_hybrid"]:
            assert search(method)
            capture(method)
        prompt = dp.build_chat_messages("leave", search("fts5_hybrid"))
        assert (
            dp.answer_detailed(
                prompt, local_only=True, model=config.GENERATE, api_base=BASE
            ).text
            == server.reply
        )
        capture("ask")
        server.fail_at = server.embeds + 1
        with pytest.raises(dp.DocpipeError):
            search("default")
        capture("error")
        subprocess.run(
            [
                sys.executable,
                "-I",
                "-c",
                "from docpipe_maestro_demo.config import prepare; prepare(); import docpipe_maestro as dp; assert dp.retrieve('leave',persist_dir='store',collection='demo_policy',local_only=True,embed_model='ollama/nomic-embed-text')",
            ],
            check=True,
        )
        capture("restart")
    reference = observations["repeat"]
    changes = {
        k: [
            f
            for f in sorted(set(reference["files"]) | set(v["files"]))
            if v["files"].get(f) != reference["files"].get(f)
        ]
        for k, v in observations.items()
    }
    same = True
    for name, value in observations.items():
        if name == "first":
            continue
        same &= not (set(changes[name]) - {"chroma.sqlite3"})
        same &= all(
            value[k] == reference[k]
            for k in (
                "sources",
                "lexical",
                "vectors_and_metadata",
                "invariant",
                "counts",
            )
        )
    same &= [
        observations[k]["lock_rows"]
        for k in ("repeat", "fresh_idle0", "fresh_idle1", "restart")
    ] == [1, 2, 3, 4]
    report = dict(
        lock=hashlib.sha256((DEMO / "uv.lock").read_bytes()).hexdigest(),
        chromadb=version("chromadb"),
        samples=observations,
        file_changes=changes,
        method="Quiescent SHA256, dp.status, immutable observation of logical FTS rows and Chroma documents, IDs, embeddings and metadata from temporary copies.",
        permitted_maintenance=[
            "Chroma 1.5.9 fresh process adds one acquire_write row on page 4 and increments both SQLite counters by one. Verify exact page pattern and hash every other byte. Deny unknown layouts."
        ],
        decision="pass" if same else "blocked",
    )
    (DEMO / "reports/persistence.json").write_text(json.dumps(report, indent=2))
    assert same, changes
