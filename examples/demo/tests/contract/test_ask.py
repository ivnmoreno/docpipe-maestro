from starlette.testclient import TestClient

from tests.conftest import validate
from tests.support.loopback import Server


def test_invalid(client: TestClient) -> None:
    options: list[dict[str, object]] = [
        {"expand_parent": False},
        {"evidence": []},
        {"model": "x"},
        {"temperature": 0.1},
    ]
    for extras in options:
        r = client.post("/api/v1/ask", json={"question": "q", **extras})
        assert validate(r)["error"]["code"] == "invalid_request"


def test_answer(client: TestClient, controlled: Server) -> None:
    assert client.post("/api/v1/setup", json={}).status_code == 200

    def ask(question: str, expected: str) -> None:
        body = validate(client.post("/api/v1/ask", json={"question": question}))
        assert body["outcome"] == expected
        assert bool(body["evidence"]) == (question != "???")

    controlled.models = ["nomic-embed-text"]
    ask("???", "empty_context_refusal")
    ask("leave", "generation_unavailable")
    controlled.models.append("qwen3.5:4b")
    ask("leave", "generated_answer")
    controlled.reply = "Not found in the provided context."
    ask("leave", "model_reported_not_found")
    controlled.fail_generation = True
    ask("leave", "generation_failed")
