"""Measure failures too. A successful assessment is distinct from authorization."""

import hashlib
import json
import os
import subprocess
import sys
from importlib.metadata import version
from pathlib import Path
from typing import Any

from tests.support.loopback import BASE, DEMO, TARGETS, service


def worker(output: Path, code: int, target: str) -> None:
    from http.client import HTTPConnection

    from docpipe_maestro_demo import config

    os.chdir(output.parent)
    for name in [".env", "docpipe.toml", ".docpipe"]:
        Path(name).write_text("PROBE_SECRET=synthetic")
    Path("work").mkdir()
    os.chdir("work")
    os.environ["HOME"] = str(output.parent)
    for key in [
        "HTTP_PROXY",
        "HTTPS_PROXY",
        "ALL_PROXY",
        "http_proxy",
        "https_proxy",
        "all_proxy",
    ]:
        os.environ[key] = "http://127.0.0.1:11436"
    visits: list[str] = []

    def observe(event: str, args: tuple[Any, ...]) -> None:
        if event == "socket.connect" and isinstance(args[1], tuple):
            visits.append("connect:" + str(args[1][0]) + ":" + str(args[1][1]))
        if event == "socket.getaddrinfo" and args[0] != "127.0.0.1":
            visits.append("dns:" + str(args[0]))
        if event == "open" and Path(str(args[0])).name in {
            ".env",
            "docpipe.toml",
            ".docpipe",
        }:
            visits.append("file")

    with service() as server:
        sys.addaudithook(observe)
        for port in (11434, 11435, 11436):
            h = HTTPConnection("127.0.0.1", port)
            h.request("GET", "/hop")
            h.getresponse().read()
            h.close()
        assert len(server.events) == 3 and len(visits) == 3
        visits.clear()
        server.events.clear()
        for name in ("OLLAMA_HOST", "OLLAMA_API_BASE"):
            for endpoint in ("http://127.0.0.1:11435", "https://example.invalid"):
                os.environ[name] = endpoint
                assert not config.prepare()
                os.environ.pop(name, None)
        assert not visits and not server.events and config.prepare()
        assert not any(
            k.lower() in {"http_proxy", "https_proxy", "all_proxy"} for k in os.environ
        )
        import docpipe_maestro as dp

        stage = Path("inputs")
        stage.mkdir()
        (stage / "test.md").write_text(
            "# Policy\n\n1.1 Synthetic policy data for testing."
        )
        cases = []
        for path in ["cold", "fallback", "generation", "warm"]:
            before = "litellm" in sys.modules
            server.legacy = path == "fallback"
            server.redirect = (code, TARGETS[target]) if code else None
            try:
                if path == "generation":
                    assert (
                        dp.answer_detailed(
                            "Synthetic",
                            model=config.GENERATE,
                            api_base=BASE,
                            local_only=True,
                        ).text
                        == server.reply
                    )
                else:
                    assert dp.ingest(
                        stage,
                        collection="demo_policy",
                        profile="POLICY",
                        embed_model=config.EMBED,
                        local_only=True,
                        persist_dir=Path(path).absolute(),
                    ).chunks_written
                outcome = "success"
            except Exception as exc:
                outcome = type(exc).__name__
            cases.append(
                dict(
                    path=path,
                    status=code,
                    target=target,
                    loaded_before=before,
                    loaded_after="litellm" in sys.modules,
                    events=server.events.copy(),
                    observations=visits.copy(),
                    outcome=outcome,
                    hops=sum(e[1] == "/hop" for e in server.events),
                    proxy=sum(e[0] == 11436 for e in server.events),
                    connections=sum(v.startswith("connect") for v in visits),
                )
            )
            visits.clear()
            server.events.clear()
    output.write_text(json.dumps(cases))


def test_transport(tmp_path: Path) -> None:
    from tests.support.loopback import isolated

    isolated()
    cases = []
    unexpected = []
    controls = [(0, "normal")] + [
        (n, t) for n in (301, 302, 303, 307, 308) for t in TARGETS
    ]
    for i, (code, target) in enumerate(controls):
        folder = tmp_path / str(i)
        folder.mkdir()
        trace = folder / "trace"
        subprocess.run(
            [
                "strace",
                "-f",
                "-e",
                "connect",
                "-o",
                str(trace),
                sys.executable,
                "-m",
                "tests.integration.test_transport",
                str(folder / "cases"),
                str(code),
                target,
            ],
            check=True,
            cwd=DEMO,
            timeout=100,
        )
        cases.extend(json.loads((folder / "cases").read_text()))
        for line in trace.read_text().splitlines():
            if "AF_INET" in line and not any(
                p in line
                for p in ["htons(11434)", "htons(11435)", "htons(11436)", "192.0.2.1"]
            ):
                unexpected.append([code, target])
    violations = [
        c
        for c in cases
        if c["hops"]
        or c["proxy"]
        or any(v != "connect:127.0.0.1:11434" for v in c["observations"])
    ]
    reached = all(
        c["events"]
        and c["events"][-1 if not c["status"] else int(c["path"] == "fallback")][2]
        == (c["status"] or 200)
        and (c["status"] or c["outcome"] == "success")
        and (c["path"] != "fallback" or c["events"][0][2] == 404)
        and c["loaded_before"] == (c["path"] in ("generation", "warm"))
        for c in cases
    )
    report = dict(
        lock=hashlib.sha256((DEMO / "uv.lock").read_bytes()).hexdigest(),
        versions={
            k: version(k)
            for k in [
                "chromadb",
                "litellm",
                "httpx",
                "httpcore",
                "requests",
                "docpipe-maestro",
            ]
        },
        isolation="unshare -Urn, sole lo, unmapped TEST-NET-1 ENETUNREACH, positive listeners 11434/5/6",
        observation="strace connect across threads plus Python audit connect/getaddrinfo/open, HTTP events. No telemetry or downloads permitted. Synthetic parent canaries and proxy, four inherited endpoint rejections per process.",
        cases=cases,
        unexpected_native=unexpected,
        reached=reached,
        violations=len(violations),
        decision="blocked"
        if violations or unexpected or not reached
        else "review required",
    )
    (DEMO / "reports/transport.json").write_text(json.dumps(report, indent=2))
    assert reached
    from docpipe_maestro_demo import config

    assert not config.TRANSPORT_VERIFIED


if __name__ == "__main__":
    worker(Path(sys.argv[1]), int(sys.argv[2]), sys.argv[3])
