from pathlib import Path

from starlette.testclient import TestClient

from tests.conftest import validate
from tests.support.loopback import Server

QUESTION = "How many days of paid annual leave do full-time employees receive each calendar year?"


def test_search(client: TestClient, controlled: Server, workspace: Path) -> None:
    import docpipe_maestro as dp

    controlled.models = ["nomic-embed-text"]
    assert client.post("/api/v1/setup", json={}).status_code == 200
    root = workspace / "runtime"

    def snapshot() -> dict[Path, bytes]:
        return {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}

    before = snapshot()
    for method, parent, threshold in [
        ("fts5_hybrid", True, None),
        ("default", False, 0),
        ("fts5_hybrid", True, 1),
    ]:
        query = dict(
            searcher=method, expand_parent=parent, top_k=10, threshold=threshold
        )
        r = client.post(
            "/api/v1/retrieve", json={"question": " " + QUESTION + "  ", **query}
        )
        assert r.status_code == 200, r.text
        actual = validate(r)["evidence"]
        ref = dp.retrieve(
            QUESTION,
            collection="demo_policy",
            persist_dir=root / "store",
            embed_model="ollama/nomic-embed-text",
            local_only=True,
            follow_crossrefs=parent,
            expand_parent=parent,
            searcher=method,
            top_k=10,
            threshold=threshold,
        )
        assert [(a["id"], a["text"], a["score"]) for a in actual] == [
            (c.id, c.text, c.score) for c in ref
        ]
        assert "vector" not in r.text
        if threshold is None:
            assert any("20 days" in a["text"] and "90" in a["text"] for a in actual)
    assert snapshot() == before
    assert not any(e[1] == "/api/generate" for e in controlled.events)
    assert (
        validate(client.post("/api/v1/retrieve", json={"question": "???"}))["evidence"]
        == []
    )
