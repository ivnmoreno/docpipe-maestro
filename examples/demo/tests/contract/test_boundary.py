import pytest
from starlette.testclient import TestClient
from starlette.types import Receive, Scope, Send

from tests.conftest import CANARY, ORIGIN


@pytest.mark.parametrize(
    ("path", "headers", "body", "code"),
    [
        ("/api/v1/setup", {}, b"{}", 403),
        ("/api/v1/setup", {"origin": "null"}, b"{}", 403),
        ("/api/v1/setup", {"origin": ORIGIN, "host": "bad"}, b"{}", 403),
        ("/api/v1/setup", {"origin": ORIGIN}, b"x" * 16385, 413),
        ("/api/v1/setup", {"origin": ORIGIN}, b"[]", 422),
        ("/api/v1/setup", {"origin": ORIGIN}, b"{}", 500),
        ("/.env", {"origin": ORIGIN}, b"{}", 404),
    ],
)
def test_boundary(path: str, headers: dict[str, str], body: bytes, code: int) -> None:
    from docpipe_maestro_demo.security import Guard

    async def broken(scope: Scope, receive: Receive, send: Send) -> None:
        raise RuntimeError(CANARY)

    c = TestClient(Guard(broken, 8766), base_url=ORIGIN, client=("127.0.0.1", 4545))
    r = c.post(
        path, headers={"content-type": "application/json", **headers}, content=body
    )
    assert (
        r.status_code == code
        and CANARY not in r.text
        and r.json()["outcome"] == "error"
    )
    assert (
        "no-store" in r.headers["cache-control"]
        and "frame-ancestors 'none'" in r.headers["content-security-policy"]
    )
