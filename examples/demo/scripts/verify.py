"""Offline mechanical verification. Never authorize operations from evidence files."""

import ast
import hashlib
import inspect
import json
import os
import subprocess  # noqa: S404
import sys
import tarfile
import tempfile
import tomllib
import zipfile
from collections.abc import Callable
from email.parser import BytesParser
from importlib.metadata import version
from importlib.util import find_spec
from pathlib import Path
from typing import Any
from xml.etree import ElementTree

from packaging.requirements import Requirement

import docpipe_maestro_demo.config as config
import docpipe_maestro_demo.fixtures as fixtures
import docpipe_maestro_demo.storage as storage

D = config.DEMO
R = config.ROOT
E = D / "reports"
BASE = "a556bc766cefc32b1db05c6235deb9db73253a02"
TOOLING = "d0800358621cb37224c78ed6ddc3cfb7c163a3cb"


def check(valid: bool, reason: str) -> None:
    if not valid:
        raise ValueError(reason)


def git(*args: str) -> bytes:
    return subprocess.check_output(  # noqa: S603 - fixed Git operations and reviewed inventory
        ["/usr/bin/git", "--no-optional-locks", *args], cwd=R
    )


def sha(file: Path) -> str:
    return hashlib.sha256(file.read_bytes()).hexdigest()


def installation() -> dict[str, Any]:
    spec = find_spec("docpipe_maestro")
    check(
        sys.version_info[:2] == (3, 12) and Path(sys.prefix) == D / ".venv",
        "interpreter",
    )
    check(
        spec is not None and spec.origin == str(R / "src/docpipe_maestro/__init__.py"),
        "engine path",
    )
    lock = tomllib.loads((D / "uv.lock").read_text())
    check(sha(D / "uv.lock") == storage.LOCK, "lock drift")
    packages = {p["name"]: p for p in lock["package"]}
    check(
        packages["docpipe-maestro"]["source"] == {"editable": "../../"},
        "engine substitution",
    )
    installed = {
        name: version(name)
        for name in [
            "docpipe-maestro",
            "fastapi",
            "pydantic",
            "uvicorn",
            "chromadb",
            "litellm",
            "httpx",
            "httpcore",
            "requests",
            "playwright",
        ]
    }
    for name, value in installed.items():
        if name != "docpipe-maestro":
            check(packages[name]["version"] == value, "metadata drift")
    for path, expected in fixtures.INVENTORY.items():
        key = "tests/fixtures/" + path
        check(
            expected
            == sha(R / key)
            == hashlib.sha256(git("show", "HEAD:" + key)).hexdigest(),
            "fixture drift",
        )
    for f in (D / "src").rglob("*.py"):
        for n in ast.walk(ast.parse(f.read_text())):
            if isinstance(n, ast.Import):
                check(
                    not any(
                        a.name.startswith(("docpipe_maestro.", "tests."))
                        for a in n.names
                    ),
                    "private engine import",
                )
            if isinstance(n, ast.ImportFrom):
                check(
                    not (n.module or "").startswith(("docpipe_maestro.", "tests.")),
                    "private import",
                )
    config.prepare()
    with tempfile.TemporaryDirectory(dir=E) as tmp:
        os.chdir(tmp)
        import docpipe_maestro as dp

        names = {
            "ingest": "path profile collection persist_dir embed_model force cleaner chunker embedder store pii_policy local_only",
            "status": "collection persist_dir store",
            "retrieve": "question collection persist_dir embed_model top_k threshold expand_parent follow_crossrefs embedder store searcher rerank reranker rerank_top_n local_only where",
            "build_chat_messages": "question sections",
            "answer_detailed": "prompt model api_base has_context temperature max_tokens timeout model_kwargs fail_on_truncation pii_policy local_only",
        }
        signatures = {}
        for name, expected in names.items():
            f = getattr(dp, name)
            check(list(inspect.signature(f).parameters) == expected.split(), name)
            signatures[name] = str(inspect.signature(f))
        check(
            dp.__version__ == installed["docpipe-maestro"] and len(dp.__all__) == 36,
            "public surface",
        )
        os.chdir(D)
    return dict(
        python=sys.version,
        versions=installed,
        lock=storage.LOCK,
        fixtures=fixtures.INVENTORY,
        signatures=signatures,
    )


def scope() -> dict[str, Any]:
    baseline = json.loads((E / "baseline.json").read_text())
    protected = [
        "src",
        "tests",
        "pyproject.toml",
        "uv.lock",
        ".specify/memory/constitution.md",
        *git("ls-tree", "-r", "--name-only", BASE, ".github/workflows")
        .decode()
        .splitlines(),
    ]
    check(not git("diff", BASE, "--", *protected), "baseline drift")
    check(
        all(sha(R / k) == v for k, v in baseline["protected"].items()),
        "initial checksum mismatch",
    )
    check(git("tag").decode().strip() == baseline["tags"], "tag changed")
    changes = set(
        git("diff", "--name-only", TOOLING).decode().splitlines()
        + git("ls-files", "--others", "--exclude-standard").decode().splitlines()
    )
    exclusions = {
        "MILESTONE_ROADMAP.md",
        "MILESTONE_STATE.md",
        "companion-environment.txt",
        "docpipe-baseline.txt",
        ".github/workflows/demo-ci.yml",
    }
    check(
        all(
            x in exclusions
            or x.startswith(("examples/demo/", "specs/016-interactive-frontend/"))
            for x in changes
        ),
        "unexpected files",
    )
    return dict(
        head=git("rev-parse", "HEAD").decode().strip(),
        branch=git("branch", "--show-current").decode().strip(),
        tags_unchanged=True,
        protected_count=len(baseline["protected"]),
        files=sorted(changes),
    )


def archives() -> dict[str, Any]:
    proj = tomllib.loads((R / "pyproject.toml").read_text())["project"]
    optional = proj["optional-dependencies"]

    def expand(group: str, alias: str) -> set[str]:
        values = set()
        for item in optional[group]:
            req = Requirement(item)
            if req.name == "docpipe-maestro":
                for child in req.extras:
                    values.update(expand(child, alias))
            else:
                values.add(str(Requirement(item + '; extra == "' + alias + '"')))
        return values

    expected = {str(Requirement(v)) for v in proj["dependencies"]}
    for group in optional:
        expected.update(expand(group, group))
    results = {}
    for ext in ["whl", "tar.gz"]:
        (file,) = (E / "dist").glob("*." + ext)
        if ext == "whl":
            with zipfile.ZipFile(file) as wheel:
                members = wheel.namelist()
                metadata = wheel.read(
                    next(n for n in members if n.endswith("/METADATA"))
                )
            check(
                "docpipe_maestro/__init__.py" in members
                and all(
                    n.startswith("docpipe_maestro/") or ".dist-info/" in n
                    for n in members
                ),
                "wheel layout",
            )
        else:
            with tarfile.open(file) as tar:
                members = tar.getnames()
                info = tar.extractfile(
                    next(n for n in members if n.endswith("/PKG-INFO"))
                )
                if not info:
                    raise ValueError("PKG-INFO missing")
                metadata = info.read()
            check(
                any(n.endswith("/src/docpipe_maestro/__init__.py") for n in members),
                "sdist layout",
            )
        leaked = [
            f
            for f in members
            if any(
                x in f
                for x in (
                    "/examples/",
                    "docpipe_maestro_demo",
                    ".demo-data",
                    "demo-ci.yml",
                    "016-interactive-frontend",
                )
            )
        ]
        msg = BytesParser().parsebytes(metadata)
        found = {str(Requirement(v)) for v in msg.get_all("Requires-Dist", [])}
        check(
            found == expected
            and set(msg.get_all("Provides-Extra", [])) == set(optional),
            "direct requirement mismatch",
        )
        check(msg["Version"] == version("docpipe-maestro"), "version mismatch")
        results[ext] = dict(
            sha256=sha(file),
            version=msg["Version"],
            members=members,
            unexpected=leaked,
            requirements=sorted(found),
        )
    (E / "archive-inspection.json").write_text(json.dumps(results, indent=2))
    check(
        not any(e["unexpected"] for e in results.values()),
        "companion included in root distribution",
    )
    return results


def coverage(name: str) -> dict[str, Any]:
    totals: dict[str, Any] = json.loads((E / (name + ".json")).read_text())["totals"]
    check(
        totals["percent_covered"] >= 80
        and totals["num_branches"] > 0
        and 5 * totals["covered_branches"] >= 4 * totals["num_branches"],
        "coverage",
    )
    return totals


def companion() -> dict[str, Any]:
    cases = ElementTree.parse(E / "companion-tests.xml").findall(".//testcase")  # noqa: S314 - local pytest artifacts
    check(bool(cases) and not any(len(c) for c in cases), "failed or skipped tests")
    browser = [
        c.attrib["classname"] + "." + c.attrib["name"]
        for c in cases
        if ".browser." in c.attrib["classname"]
    ]
    check(
        all(
            any("test_" + module + "." in b for b in browser)
            for module in ("dashboard", "setup", "evidence", "answers", "recovery")
        ),
        "browser journeys",
    )
    return dict(
        coverage=coverage("companion-coverage"),
        tests=len(cases),
        chromium=(E / "chromium.txt").read_text(),
        browser=browser,
    )


if __name__ == "__main__":
    E.mkdir(exist_ok=True)
    jobs: dict[str, Callable[[], dict[str, Any]]] = {
        "install": installation,
        "scope": scope,
        "archives": archives,
        "companion": companion,
        "engine": lambda: {v: coverage("root-" + v) for v in ("3.11", "3.12", "3.13")},
    }
    for job in sys.argv[1:] or jobs:
        (E / ("verify-" + job + ".json")).write_text(json.dumps(jobs[job](), indent=2))
        print(job, "verified")
