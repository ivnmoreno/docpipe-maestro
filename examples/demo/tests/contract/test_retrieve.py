import pytest
from starlette.testclient import TestClient

from tests.conftest import validate
from tests.support.loopback import Server


@pytest.mark.parametrize(
    "body",
    [
        "{}",
        '{"question":1}',
        '{"question":" "}',
        '{"question":"x","top_k":1.0}',
        '{"question":"x","top_k":1e0}',
        '{"question":"x","threshold":false}',
        '{"question":"x","threshold":NaN}',
        '{"question":"x","expand_parent":false,"follow_crossrefs":true}',
    ],
)
def test_invalid(client: TestClient, body: str) -> None:
    r = client.post(
        "/api/v1/retrieve", content=body, headers={"content-type": "application/json"}
    )
    assert r.status_code == 422
    validate(r)


def test_options(client: TestClient, controlled: Server) -> None:
    for key, value in [
        ("searcher", "custom"),
        ("top_k", True),
        ("top_k", 11),
        ("top_k", 0),
        ("top_k", "4"),
        ("threshold", -1),
        ("threshold", 1.01),
        ("expand_parent", 1),
        ("follow_crossrefs", None),
        ("question", "x" * 2001),
        ("model", "x"),
        ("where", {}),
        ("rerank", True),
    ]:
        assert (
            client.post(
                "/api/v1/retrieve", json={"question": "q", key: value}
            ).status_code
            == 422
        )
    r = client.post("/api/v1/retrieve", json={"question": "q"})
    assert validate(r)["error"]["code"] == "setup_required"
