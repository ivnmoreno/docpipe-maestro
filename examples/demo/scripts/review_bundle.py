"""Package an explicit allowlist. Missing review evidence never becomes a pass."""

import hashlib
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
    with zipfile.ZipFile(archive, "w") as out:
        for name, data in sorted(inputs.items()):
            info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.external_attr = (0o100755 if name.endswith(".sh") else 0o100644) << 16
            out.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(archive) as check:
        ensure(
            check.testzip() is None
            and check.namelist() == sorted(inputs)
            and all(check.read(n) == d for n, d in inputs.items()),
            "archive verification",
        )
    print(
        len(inputs),
        "reviewed entries",
        hashlib.sha256(archive.read_bytes()).hexdigest(),
    )


if __name__ == "__main__":
    main()
