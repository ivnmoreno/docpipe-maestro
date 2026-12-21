import asyncio
from pathlib import Path
from typing import Any

import httpx

from . import config, engine
from .errors import Failure, classify
from .schemas import Preflight
from .security import decode


def models(data: dict[str, Any]) -> tuple[str, str, str]:
    entries = data.get("models")
    if not isinstance(entries, list):
        raise ValueError
    found = set()
    expected = [name.split("/")[1] for name in (config.EMBED, config.GENERATE)]
    for item in entries:
        name = item.get("name") if isinstance(item, dict) else None
        if not isinstance(name, str) or not name or name.strip() != name:
            raise ValueError
        short = name
        if name.endswith(":latest") and name.count(":") == 1:
            short = name.removesuffix(":latest")
        if short in expected:
            if (
                short in found
                or item.get("model", name) != name
                or item.get("remote_host")
                or item.get("remote_model")
            ):
                raise ValueError
            found.add(short)
    return (
        "reachable",
        "present" if expected[0] in found else "missing",
        "present" if expected[1] in found else "missing",
    )


async def inventory() -> tuple[str, str, str]:
    async with (
        asyncio.timeout(2),
        httpx.AsyncClient(trust_env=False, follow_redirects=False) as client,
        client.stream(
            "GET", config.BASE + "/api/tags", headers={"Accept-Encoding": "identity"}
        ) as response,
    ):
        if (
            response.status_code != 200
            or response.headers.get("content-encoding", "identity") != "identity"
        ):
            raise ValueError
        body = bytearray()
        async for part in response.aiter_raw():
            if len(body) + len(part) > 1048576:
                raise ValueError
            body.extend(part)
        return models(decode(bytes(body)))


def probe() -> tuple[str, str, str]:
    try:
        return asyncio.run(inventory())
    except (ValueError, Failure):
        return ("invalid", "unknown", "unknown")
    except (TimeoutError, httpx.HTTPError, OSError):
        return ("unavailable", "unknown", "unknown")


def readiness() -> tuple[str, str, str]:
    if not config.model_access():
        return ("blocked", "unknown", "unknown")
    return probe()


def check(root: Path) -> Preflight:
    service, embedding, generation = readiness()
    issues = []
    if service != "reachable":
        issues.append(
            Failure(
                "locality_blocked" if service == "blocked" else "service_unavailable"
            ).problem
        )
    for name, value in (("embedding", embedding), ("generation", generation)):
        if value == "missing":
            issues.append(Failure(name + "_missing").problem)
    try:
        state, _, _ = engine.status(root)
        if state != "ready":
            issues.append(Failure("setup_required").problem)
    except Exception as exc:
        issue = classify(exc).problem
        issues.append(issue)
        state = {"unsafe_store": "unsafe", "model_mismatch": "model_mismatch"}.get(
            issue.code, "unavailable"
        )
    return Preflight.model_validate(
        dict(
            service=service,
            embedding=embedding,
            generation=generation,
            collection_state=state,
            issues=issues,
        )
    )


def require_embedding() -> str:
    service, embedding, generation = readiness()
    if service == "blocked":
        raise Failure("locality_blocked")
    if service != "reachable":
        raise Failure("service_unavailable")
    if embedding != "present":
        raise Failure("embedding_missing")
    return generation
