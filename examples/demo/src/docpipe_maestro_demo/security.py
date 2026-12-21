import json
import re
from time import monotonic
from typing import Any

from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from .errors import Failure, classify
from .schemas import result

ASSETS = {"/": "index.html"} | {
    "/" + name: name
    for name in (
        "styles.css",
        "main.js",
        "dashboard.js",
        "query.js",
        "api.js",
        "results.js",
        "state.js",
        "logo.svg",
    )
}
METHODS = {
    **dict.fromkeys(ASSETS, "GET"),
    **{"/api/v1/" + k: "GET" for k in ("health", "preflight", "collection")},
    **{"/api/v1/" + k: "POST" for k in ("setup", "retrieve", "ask")},
}
HEADERS = {
    "Content-Security-Policy": "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'; object-src 'none'",
    "Cache-Control": "no-store",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Cross-Origin-Resource-Policy": "same-origin",
}
LIMIT = 16384


def unique(items: list[tuple[str, Any]]) -> dict[str, Any]:
    obj = dict(items)
    if len(obj) != len(items):
        raise ValueError
    return obj


def decode(body: bytes) -> dict[str, Any]:
    try:
        obj = json.loads(body.decode("utf8"), object_pairs_hook=unique)
        if not isinstance(obj, dict):
            raise ValueError
        json.dumps(obj, allow_nan=False, ensure_ascii=False).encode()
        return obj
    except (ValueError, RecursionError) as exc:
        raise Failure("invalid_request") from exc


class Guard:
    def __init__(self, app: ASGIApp, port: int):
        self.app = app
        self.host = f"127.0.0.1:{port}"

    async def check(self, r: Request) -> None:
        h = r.headers
        origins = h.getlist("origin")
        site = h.getlist("sec-fetch-site")
        if (
            not r.client
            or r.client.host != "127.0.0.1"
            or h.getlist("host") != [self.host]
            or ((origins or r.method == "POST") and origins != ["http://" + self.host])
            or len(site) > 1
            or (
                r.url.path.startswith("/api/")
                and site
                and site[0] not in ("same-origin", "none")
            )
        ):
            raise Failure("forbidden")
        path = r.scope["path"]
        if path not in METHODS or r.scope.get("raw_path") != path.encode():
            raise Failure("not_found")
        if r.method != METHODS[path]:
            raise Failure("method_not_allowed")
        if r.scope["query_string"] or "content-encoding" in h:
            raise Failure("invalid_request")
        if r.method == "POST" and (
            len(h.getlist("content-type")) != 1
            or not re.fullmatch(
                r'application/json(?:\s*;\s*charset=(?:utf-8|"utf-8"))?',
                h["content-type"],
                flags=re.I,
            )
        ):
            raise Failure("unsupported_media")
        size = h.get("content-length")
        if (
            len(h.getlist("content-length")) > 1
            or h.getlist("transfer-encoding") not in ([], ["chunked"])
            or (
                size is not None
                and ("transfer-encoding" in h or not re.fullmatch("[0-9]+", size))
            )
        ):
            raise Failure("invalid_request")
        if size and (len(size) > 10 or int(size) > LIMIT):
            raise Failure("too_large")
        buf = bytearray()
        async for part in r.stream():
            if len(buf) + len(part) > LIMIT:
                raise Failure("too_large")
            buf.extend(part)
        if (size and len(buf) != int(size)) or (buf and r.method == "GET"):
            raise Failure("invalid_request")
        if r.method == "POST":
            r.state.payload = decode(bytes(buf))

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] == "websocket":
            await send({"type": "websocket.close", "code": 1008})
            return
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        started = False

        async def secured(msg: Message) -> None:
            nonlocal started
            if msg["type"] == "http.response.start":
                started = True
                msg["headers"].extend(
                    (k.lower().encode(), v.encode()) for k, v in HEADERS.items()
                )
            await send(msg)

        r = Request(scope, receive)
        r.state.start = monotonic()
        try:
            await self.check(r)
            await self.app(scope, receive, secured)
        except Exception as exc:
            if started:
                return
            err = classify(exc)
            headers = {"Allow": METHODS[scope["path"]]} if err.status == 405 else {}
            await JSONResponse(
                result(r.state.start, "error", error=err.problem.model_dump()),
                err.status,
                headers=headers,
            )(scope, receive, secured)
