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
        assert config.prepare()
        observed = config.install_transport()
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
            if path == "fallback":
                # A populated collection lets us exercise real warm retrieval
                # even if the first request intentionally failed.
                server.redirect = None
                assert dp.ingest(
                    stage,
                    collection="demo_policy",
                    profile="POLICY",
                    embed_model=config.EMBED,
                    local_only=True,
                    persist_dir=Path("prepared").absolute(),
                ).chunks_written
                assert "litellm" not in sys.modules
            if path == "warm" and code:
                server.redirect = None
                assert (
                    dp.answer_detailed(
                        "Synthetic",
                        model=config.GENERATE,
                        api_base=BASE,
                        local_only=True,
                    ).text
                    == server.reply
                )
            if path in ("warm", "fallback"):
                assert all(v == "connect:127.0.0.1:11434" for v in visits)
                assert all(e[0] == 11434 and e[2] == 200 for e in server.events)
                visits.clear()
                observed.clear()
                server.events.clear()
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
                elif path == "warm":
                    assert dp.retrieve(
                        "policy",
                        collection="demo_policy",
                        embed_model=config.EMBED,
                        local_only=True,
                        persist_dir=Path("prepared").absolute(),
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
                    guarded=list(observed),
                    outcome=outcome,
                    hops=sum(e[1] == "/hop" for e in server.events),
                    proxy=sum(e[0] == 11436 for e in server.events),
                    connections=sum(v.startswith("connect") for v in visits),
                )
            )
            visits.clear()
            server.events.clear()
            observed.clear()

        # Exercise the installed guard directly, independently of redirect
        # handling. Even same-port path or Host overrides must fail before I/O.
        import httpx

        transport = vars(sys.modules["litellm"])["sync_transport"]
        url = BASE + "/api/embed"
        for method, destination, headers in [
            ("GET", url, {}),
            ("POST", BASE + "/api/pull", {}),
            ("POST", TARGETS["port"], {}),
            ("POST", TARGETS["external"], {}),
            ("POST", url, {"Host": "localhost:11434"}),
            ("POST", url, {"Authorization": "synthetic"}),
            ("POST", url, {"Proxy-Authorization": "synthetic"}),
            ("POST", url, {"Cookie": "synthetic"}),
        ]:
            request = httpx.Request(method, destination, headers=headers)
            try:
                transport.handle_request(request)
            except httpx.UnsupportedProtocol:
                assert observed.pop() == ("denied", 0)
            else:
                raise AssertionError("Unexpected transport permission")
        assert not visits and not server.events and not observed
    output.write_text(json.dumps(cases))


def test_transport(tmp_path: Path) -> None:
    from tests.support.loopback import isolated

    boundary = isolated()
    cases = []
    native = []
    # Fresh interpreters keep rejected endpoint decisions sticky and independent.
    for name in ("OLLAMA_HOST", "OLLAMA_API_BASE"):
        for endpoint in ("http://127.0.0.1:11435", "https://example.invalid"):
            check = subprocess.run(
                [
                    "strace",
                    "-f",
                    "-e",
                    "connect,sendto,sendmsg,sendmmsg",
                    "-s",
                    "0",
                    sys.executable,
                    "-I",
                    "-c",
                    "from docpipe_maestro_demo import config; assert not config.prepare(); from docpipe_maestro_demo import preflight; assert preflight.readiness()[0]=='blocked'",
                ],
                cwd=tmp_path,
                env={**os.environ, name: endpoint},
                capture_output=True,
                timeout=20,
            )
            assert check.returncode == 0 and b"AF_INET" not in check.stderr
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
                "connect,sendto,sendmsg,sendmmsg",
                "-s",
                "0",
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
        lines = [line for line in trace.read_text().splitlines() if "AF_INET" in line]
        # Exactly one ENETUNREACH negative control, then three positive controls.
        assert 'inet_addr("192.0.2.1")' in lines[0] and "ENETUNREACH" in lines[0]

        def local(line: str, port: int) -> bool:
            return (
                "connect(" in line
                and 'inet_addr("127.0.0.1")' in line
                and f"htons({port})" in line
            )

        assert all(local(lines[j], 11433 + j) for j in (1, 2, 3))
        bad = sum(not local(line, 11434) for line in lines[4:])
        if bad:
            unexpected.append([code, target, bad])
        native.append(
            dict(code=code, target=target, attempts=len(lines) - 4, unauthorized=bad)
        )

    def valid_case(c: dict[str, Any]) -> bool:
        path = c["path"]
        status = c["status"] or 200
        events = c["events"]
        endpoint = "/api/generate" if path == "generation" else "/api/embed"
        direct = int(path in ("cold", "fallback"))
        expected = ([[11434, "/api/embed", 404]] if path == "fallback" else []) + [
            [11434, endpoint, status]
        ]
        return (
            events[: len(expected)] == expected
            and all(e == [11434, "/api/show", 200] for e in events[len(expected) :])
            and c["guarded"] == [e[1:] for e in events[direct:]]
            and c["loaded_before"] == (path in ("generation", "warm"))
            and c["loaded_after"] == (path != "cold")
            and c["outcome"] == ("success" if status == 200 else "DocpipeError")
            and not c["hops"]
            and not c["proxy"]
            and c["observations"] == ["connect:127.0.0.1:11434"] * len(events)
        )

    violations = [c for c in cases if not valid_case(c)]
    reached = [(c["status"], c["target"], c["path"]) for c in cases if c["events"]] == [
        (status, target, path)
        for status, target in controls
        for path in ("cold", "fallback", "generation", "warm")
    ]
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
        isolation=boundary
        + ", sole lo, TEST-NET-1 ENETUNREACH, positive listeners 11434/5/6",
        native=native,
        observation="strace connect/sendto/sendmsg/sendmmsg across threads plus Python audit connect/getaddrinfo/open, HTTP events. No telemetry or downloads permitted. Synthetic parent canaries and proxy, four isolated inherited endpoint rejections before traffic. Eight direct method, URL, Host and credential denials per worker without I/O.",
        cases=cases,
        unexpected_native=unexpected,
        reached=reached,
        violations=len(violations),
        decision="blocked"
        if violations or unexpected or not reached
        else "controlled matrix passed; live authorization withheld",
    )
    (DEMO / "reports/transport.json").write_text(json.dumps(report, indent=2))
    assert reached and not unexpected and not violations, [
        (c["path"], c["status"], c["target"]) for c in violations
    ]
    from docpipe_maestro_demo import config

    assert not config.TRANSPORT_VERIFIED


if __name__ == "__main__":
    worker(Path(sys.argv[1]), int(sys.argv[2]), sys.argv[3])
