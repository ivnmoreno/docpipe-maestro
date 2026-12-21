from pathlib import Path

import pytest
from starlette.testclient import TestClient

from tests.conftest import validate


def test_dashboard(client: TestClient, workspace: Path) -> None:
    import docpipe_maestro as dp

    assert validate(client.get("/api/v1/health"))["engine_version"] == dp.__version__
    state = validate(client.get("/api/v1/preflight"))
    assert (
        state["service"] == "blocked"
        and state["embedding"] == state["generation"] == "unknown"
    )
    assert validate(client.get("/api/v1/collection"))["status"]["total_sources"] == 0
    (workspace / "runtime/store/foreign").touch()
    assert validate(client.get("/api/v1/preflight"))["collection_state"] == "unsafe"
    assert validate(client.get("/api/v1/collection"))["error"]["code"] == "unsafe_store"


@pytest.mark.parametrize(
    "path",
    [
        "/docs",
        "/openapi.json",
        "/.env",
        "/.demo-data/store",
        "/api/v1/health/",
        "/index.html",
    ],
)
def test_routes(client: TestClient, path: str) -> None:
    assert client.get(path).status_code == 404
    assert client.get("/", headers={"host": "localhost"}).status_code == 403
    assert client.get("/").headers["x-content-type-options"] == "nosniff"
