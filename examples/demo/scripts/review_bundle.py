"""Package an explicit allowlist. Missing review evidence never becomes a pass."""

import hashlib
import io
import json
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

D = Path(__file__).resolve().parents[1]
R = D.parents[1]
E = D / "reports"
VERSIONS = ("3.11", "3.12", "3.13")


def ensure(ok: bool, message: str) -> None:
    if not ok:
        raise ValueError(message)


def sources() -> set[Path]:
    paths = {
        D / n
        for n in (
            ".gitignore",
            "README.md",
            "pyproject.toml",
            "uv.lock",
            "scripts/isolated.sh",
            "scripts/verify.py",
            "scripts/review_bundle.py",
            "tests/conftest.py",
            "tests/__init__.py",
            "tests/support/loopback.py",
            "tests/support/__init__.py",
            "src/docpipe_maestro_demo/py.typed",
        )
    }
    paths.update(
        D / "site" / n
        for n in "index.html styles.css logo.svg main.js results.js dashboard.js query.js state.js api.js".split()
    )
    paths.update(
        D / "src/docpipe_maestro_demo" / (n + ".py")
        for n in "__init__ __main__ app config engine errors fixtures operations preflight query schemas security setup storage".split()
    )
    for directory, names in {
        "integration": "launch ownership store_lifecycle transport security concurrency setup refusal retrieval",
        "browser": "answers dashboard evidence setup recovery",
        "contract": "ask retrieve boundary dashboard setup recovery",
    }.items():
        paths.add(D / "tests" / directory / "__init__.py")
        paths.update(
            D / "tests" / directory / ("test_" + n + ".py") for n in names.split()
        )
    actual = {
        p
        for sub in ("tests", "scripts", "site", "src")
        for p in (D / sub).rglob("*")
        if p.is_file() and "__pycache__" not in p.parts
    }
    ensure(not (actual - paths), "unreviewed companion source")
    paths.update(
        [
            R / ".github/workflows/demo-ci.yml",
            R / "pyproject.toml",
            R / ".specify/scripts/bash/markdown_sections.py",
            R / "specs/016-interactive-frontend/tasks.md",
        ]
    )
    return paths


def read(path: Path) -> bytes:
    ensure(
        path.resolve() == path and path.is_file() and path.stat().st_nlink == 1,
        "unexpected input " + path.name,
    )
    data = path.read_bytes()
    if path.suffix == ".png":
        ensure(data.startswith(b"\x89PNG\r\n\x1a\n"), "invalid screenshot")
        return data
    text = data.decode()
    if path.parent == E:
        text = text.replace(str(R) + "/", "")
        if path.suffix == ".xml":
            doc = ET.fromstring(text)  # noqa: S314 - local pytest output
            for element in doc.iter():
                element.attrib.pop("hostname", None)
                if element.tag in {"failure", "error", "system-out", "system-err"}:
                    element.clear()
            text = ET.tostring(doc, encoding="unicode")
    ensure(
        not re.search(
            r"/ho[m]e/[^/]+/|/Use[r]s/[^/]+/|BEGIN [A-Z ]*PRIVATE KEY|(?:sk-|ghp_)[A-Za-z0-9]{24,}",
            text,
        ),
        "unsafe text " + path.name,
    )
    if path.parent == E:
        ensure("synthetic-private-value" not in text, "test canary")
    return text.encode()


def main() -> None:
    inputs = {str(p.relative_to(R)): read(p) for p in sources()}
    required = "test_summary.json failures_only.log acceptance.json baseline.json verify-install.json verify-engine.json verify-companion.json verify-scope.json fixtures.json transport.json persistence.json refusal.json offline.json archive-inspection.json health.json preflight.json collection.json alternate.json dashboard.png query.png companion-coverage.json companion-tests.xml chromium.txt minimal.xml".split()
    required.extend(
        [
            "checkpoint.json",
            "checkpoint.patch",
            "coverage-review.json",
            "dependency-proposal.md",
            "dependency-experiments.json",
            "docker-review.md",
            "quality.json",
            "verify-archives.json",
            "packaging.json",
        ]
    )
    for v in VERSIONS:
        required.extend(
            name + "-" + v + ".xml" for name in ("api", "reverse", "pii", "root")
        )
        required.append("root-" + v + ".json")
    gates = json.loads(read(E / "acceptance.json"))
    ensure(set(gates) == {f"AC-{i:02}" for i in range(1, 11)}, "AC index")
    for item in gates.values():
        ensure(
            bool(item["commands"] and item["status"] and item["evidence"]),
            "incomplete gate",
        )
    for name in required:
        inputs[name] = read(E / name)
    missing = []
    for name in ("live.json", "answer.json", "fidelity.md"):
        if (E / name).exists():
            inputs[name] = read(E / name)
        else:
            missing.append(name)
    summary = json.loads(inputs["test_summary.json"])
    checkpoint = json.loads(inputs["checkpoint.json"])
    ensure(
        summary["head"] == checkpoint["head"]
        and summary["dirty"] == checkpoint["dirty"],
        "checkpoint mismatch",
    )
    ensure(
        hashlib.sha256(inputs["checkpoint.patch"]).hexdigest()
        == checkpoint["patch_sha256"],
        "checkpoint patch mismatch",
    )
    for path, digest in checkpoint["changed_sources"].items():
        ensure(
            path in inputs and hashlib.sha256(inputs[path]).hexdigest() == digest,
            "stale source: " + path,
        )
    ensure(
        summary["total_errors"] == len(summary["failed_checks"])
        and (summary["passed"] is False or not (summary["failed_checks"] or missing)),
        "inconsistent remediation status",
    )
    ensure(
        summary["missing_live_evidence"] == missing, "live evidence manifest mismatch"
    )
    ensure(
        all(k in inputs for g in gates.values() for k in g["evidence"]),
        "unknown evidence",
    )
    inputs["SHA256SUMS"] = "".join(
        hashlib.sha256(data).hexdigest() + "  " + key + "\n"
        for key, data in sorted(inputs.items())
    ).encode()
    archive = E / "review_bundle.zip"
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as out:
        for name, data in sorted(inputs.items()):
            info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.external_attr = (0o100755 if name.endswith(".sh") else 0o100644) << 16
            out.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(buffer) as check:
        ensure(
            check.testzip() is None
            and check.namelist() == sorted(inputs)
            and all(check.read(n) == d for n, d in inputs.items()),
            "archive verification",
        )
    data = buffer.getvalue()
    ensure(not archive.is_symlink(), "unsafe archive destination")
    if archive.exists():
        previous = archive.read_bytes()
        if previous != data:
            digest = hashlib.sha256(previous).hexdigest()
            historical = E / f"review_bundle-{digest[:12]}.zip"
            if not historical.exists():
                with historical.open("xb") as backup:
                    backup.write(previous)
            ensure(
                not historical.is_symlink() and historical.read_bytes() == previous,
                "historical archive mismatch",
            )
    with archive.with_suffix(".partial").open("xb") as staged:
        staged.write(data)
    archive.with_suffix(".partial").replace(archive)
    ensure(archive.read_bytes() == data, "archive write mismatch")
    print(
        len(inputs),
        "reviewed entries",
        hashlib.sha256(archive.read_bytes()).hexdigest(),
    )


if __name__ == "__main__":
    main()
