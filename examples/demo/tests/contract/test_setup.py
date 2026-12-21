from starlette.testclient import TestClient

from tests.conftest import validate
from tests.support.loopback import Server


def test_block(client: TestClient) -> None:
    for body, code in [({"path": "unsafe"}, 422), ({}, 403)]:
        r = client.post("/api/v1/setup", json=body)
        assert r.status_code == code
        validate(r)
    assert (
        client.post("/api/v1/setup", json={}, headers={"origin": "null"}).status_code
        == 403
    )


def test_setup(client: TestClient, controlled: Server) -> None:
    controlled.models = []
    assert (
        validate(client.post("/api/v1/setup", json={}))["error"]["code"]
        == "embedding_missing"
    )
    controlled.models = ["nomic-embed-text"]
    first = validate(client.post("/api/v1/setup", json={}))
    assert first["outcome"] == "initialized" and first["status"]["total_sources"] == 5
    repeat = validate(client.post("/api/v1/setup", json={}))
    assert repeat["status"] == first["status"] and len(repeat["ingest"]["skipped"]) == 5
    assert (
        repeat["ingest"]["chunks_written"] == repeat["ingest"]["parents_written"] == 0
    )
