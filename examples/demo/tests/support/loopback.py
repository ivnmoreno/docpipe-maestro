"""Only inside scripts/isolated.sh. No forwarding, even on errors."""

import errno
import json
import os
import socket
import threading
from collections.abc import Iterator
from contextlib import ExitStack, contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

BASE = "http://127.0.0.1:11434"
TARGETS = {
    "same": BASE + "/hop",
    "port": "http://127.0.0.1:11435/hop",
    "external": "http://192.0.2.1:11435/hop",
}
DEMO = Path(__file__).resolve().parents[2]


def isolated() -> str:
    """Verify kernel state before any fixed-port listener or model request."""
    mapping = Path("/proc/self/uid_map").read_text().split()
    status = Path("/proc/self/status").read_text().splitlines()
    caps = next(line.split()[1] for line in status if line.startswith("CapEff:"))
    sandbox = (
        Path("/.dockerenv").is_file()
        and os.geteuid() != 0
        and int(caps, 16) == 0
        and any(line.split() == ["NoNewPrivs:", "1"] for line in status)
    )
    mapped = (
        len(mapping) == 3
        and mapping[0] == "0"
        and mapping[2] == "1"
        and os.geteuid() == 0
    )

    if (
        socket.if_nameindex() != [(1, "lo")]
        or not (mapped or sandbox)
        or any(
            line.split()[0] != "lo"
            for line in Path("/proc/net/route").read_text().splitlines()[1:]
        )
    ):
        raise RuntimeError("Run via scripts/isolated.sh")
    with socket.socket() as sock:
        if sock.connect_ex(("192.0.2.1", 11435)) != errno.ENETUNREACH:
            raise RuntimeError("Network boundary absent")
    return (
        "mapped user and network namespaces"
        if mapped
        else "Docker network none, non-root, zero capabilities"
    )


class Server:
    def __init__(self) -> None:
        self.events: list[tuple[int, str, int]] = []
        self.models = ["nomic-embed-text:latest", "qwen3.5:4b"]
        self.reply = "Synthetic control"
        self.redirect: tuple[int, str] | None = None
        self.legacy = False
        self.fail_at = 0
        self.embeds = 0
        self.fail_generation = False
        self.inventory: Any = None
        self.delay = 0.0

    def respond(self, path: str, data: dict[str, Any]) -> tuple[int, Any]:
        if path == "/hop" or path.startswith("http"):
            return 400, {}
        if path not in {"/api/embed", "/api/generate", "/api/show", "/api/tags"}:
            return 400, {}
        if "embed" in path:
            self.embeds += 1
            if self.legacy:
                self.legacy = False
                return 404, "page not found"
            if self.fail_at == self.embeds:
                return 500, {}
        if self.redirect:
            return self.redirect[0], {}
        if path == "/api/tags":
            if self.delay:
                threading.Event().wait(self.delay)
            return 200, self.inventory if self.inventory is not None else {
                "models": [{"name": n, "model": n} for n in self.models]
            }
        if "embed" in path:
            items = data.get("input", ["x"])
            return 200, {
                "embeddings": [[1.0, 0.2, 0.3, 0.4] for _ in items],
                "embedding": [1.0, 0.2, 0.3, 0.4],
            }
        if self.fail_generation:
            return 500, {}
        return 200, {
            "model": "qwen3.5:4b",
            "created_at": "2026-01-01T00:00:00Z",
            "response": self.reply,
            "message": {"role": "assistant", "content": self.reply},
            "done": True,
            "done_reason": "stop",
            "prompt_eval_count": 10,
            "eval_count": 3,
        }


@contextmanager
def service() -> Iterator[Server]:
    isolated()
    state = Server()

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            body = self.rfile.read(int(self.headers.get("content-length", 0)))
            code, result = state.respond(self.path, json.loads(body or b"{}"))
            state.events.append((self.connection.getsockname()[1], self.path, code))
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            if code in range(300, 400) and state.redirect:
                self.send_header("Location", state.redirect[1])
            self.end_headers()
            try:
                self.wfile.write(json.dumps(result).encode())
            except OSError:
                pass

        do_POST = do_GET

        def log_message(self, format: str, *args: Any) -> None:
            pass

    with ExitStack() as stack:
        for port in (11434, 11435, 11436):
            server = stack.enter_context(
                ThreadingHTTPServer(("127.0.0.1", port), Handler)
            )
            thread = threading.Thread(
                target=server.serve_forever, args=(0.02,), daemon=True
            )
            thread.start()
            stack.callback(server.shutdown)
        yield state
