import subprocess  # noqa: S404
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from importlib.metadata import version
from pathlib import Path

import docpipe_maestro as dp
from fastapi import FastAPI, Request
from starlette.responses import JSONResponse, Response

from . import config, engine, preflight, query, setup
from .errors import classify
from .operations import Gate, trusted
from .schemas import AskRequest, Health, RetrieveRequest, SetupRequest, result
from .security import ASSETS, METHODS, Guard


def identity() -> Health:
    installed = version("docpipe-maestro")
    if installed != dp.__version__:
        raise ValueError
    revision = None
    dirty = None

    def git(*args: str) -> str:
        return subprocess.check_output(  # noqa: S603 - fixed Git commands, no user arguments
            ["/usr/bin/git", "--no-optional-locks", *args],
            cwd=config.ROOT,
            timeout=2,
            stderr=subprocess.DEVNULL,
            text=True,
            env={"GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1"},
        ).strip()

    try:
        revision = git("rev-parse", "HEAD")
        dirty = bool(git("status", "--porcelain"))
    except (OSError, subprocess.SubprocessError):
        pass
    return Health(engine_version=installed, revision=revision, dirty=dirty)


def create(root: Path, port: int) -> Guard:
    health = identity()
    gate = Gate()

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        yield
        gate.drain()

    api = FastAPI(
        lifespan=lifespan,
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
        redirect_slashes=False,
    )

    def dispatch(request: Request) -> Response:
        start = request.state.start
        path = request.scope["path"]
        try:
            if path in ASSETS:
                file = config.DEMO / "site" / ASSETS[path]
                trusted(file)
                if file.stat().st_nlink != 1:
                    raise ValueError
                return Response(
                    file.read_bytes(),
                    media_type={
                        ".js": "text/javascript",
                        ".css": "text/css",
                        ".html": "text/html",
                        ".svg": "image/svg+xml",
                    }[file.suffix],
                )
            if path == "/api/v1/health":
                return JSONResponse(result(start, "health", **health.model_dump()))
            if path == "/api/v1/setup" and request.state.payload:
                from .errors import Failure

                raise Failure("invalid_request")
            q = (
                AskRequest.parse(request.state.payload)
                if path.endswith("/ask")
                else RetrieveRequest.parse(request.state.payload)
                if path.endswith("/retrieve")
                else None
            )
            with gate.enter():
                if q is not None:
                    return query.search(root, q, start)
                if path == "/api/v1/setup":
                    SetupRequest.model_validate(request.state.payload)
                    return JSONResponse(
                        result(start, "initialized", **setup.initialize(root))
                    )
                if path == "/api/v1/preflight":
                    return JSONResponse(
                        result(start, "preflight", **preflight.check(root).model_dump())
                    )
                if path == "/api/v1/collection":
                    state, view, _ = engine.status(root)
                    return JSONResponse(
                        result(
                            start,
                            "collection",
                            collection_state=state,
                            status=view.model_dump(),
                        )
                    )
                raise ValueError
        except Exception as exc:
            err = classify(exc)
            return JSONResponse(
                result(start, "error", error=err.problem.model_dump()), err.status
            )

    for path, method in METHODS.items():
        api.add_api_route(path, dispatch, methods=[method])
    return Guard(api, port)
