import inspect
import json
import os
import subprocess
import sys
from pathlib import Path
from time import monotonic
from types import FrameType
from typing import Any
from unittest.mock import patch

from tests.support.loopback import DEMO, service


def worker(work: Path) -> None:
    os.chdir(work)
    from docpipe_maestro_demo import config

    config.prepare()
    import docpipe_maestro as dp
    import litellm

    from docpipe_maestro_demo import preflight, query, setup
    from docpipe_maestro_demo.operations import instance
    from docpipe_maestro_demo.schemas import AskRequest, RetrieveRequest

    target = inspect.unwrap(litellm.completion).__code__
    count = 0

    def observe(frame: FrameType, event: str, arg: Any) -> None:
        nonlocal count
        if event == "call" and frame.f_code is target:
            count += 1

    with (
        service() as server,
        instance(work / "instance") as root,
        patch.object(preflight, "readiness", preflight.probe),
    ):
        server.models = ["nomic-embed-text"]
        setup.initialize(root)
        sys.setprofile(observe)
        response = query.search(root, RetrieveRequest(question="???"), monotonic())
        assert not json.loads(bytes(response.body))["evidence"] and count == 0
        refusal = "Not found in the provided context."

        def ask(text: str) -> dict[str, Any]:
            body: dict[str, Any] = json.loads(
                bytes(query.search(root, AskRequest(question=text), monotonic()).body)
            )
            return body

        empty = ask("???")
        assert (
            empty["outcome"] == "empty_context_refusal"
            and not empty["evidence"]
            and count == 0
        )
        gen = empty["generation"]
        assert (
            gen["text"] == refusal
            and gen["elapsed_seconds"] == 0
            and gen["truncated"] is False
        )
        assert all(
            gen[key] is None
            for key in [
                "finish_reason",
                "total_tokens",
                "reasoning_tokens",
                "completion_tokens",
                "prompt_tokens",
            ]
        )
        assert (
            dp.answer_detailed(
                dp.build_chat_messages("control", []),
                has_context=False,
                model=config.GENERATE,
                api_base=config.BASE,
                local_only=True,
            ).text
            == refusal
        )
        try:
            dp.answer_detailed(
                "control",
                has_context=False,
                model=config.GENERATE,
                api_base="https://invalid.invalid",
                local_only=True,
            )
        except dp.DocpipeError:
            pass
        else:
            raise AssertionError
        assert count == 0
        server.models.append("qwen3.5:4b")
        server.reply = refusal
        report = {
            "observer": "sys.setprofile on unwrapped public litellm.completion, separate process",
            "retrieve": count,
            "empty": empty,
            "controlled_empty_calls": count,
        }
        control = ask("leave")
        sys.setprofile(None)
        assert (
            count == 1
            and control["evidence"]
            and control["outcome"] == "model_reported_not_found"
        )
        report.update(
            nonempty_calls=count,
            positive=control["outcome"],
            mechanism="Real fts5_hybrid ??? on five indexed samples, synthetic embeddings, generation model absent. Positive control returns same text via loopback.",
        )
        (DEMO / "reports/refusal.json").write_text(json.dumps(report, indent=2))


def test_refusal(workspace: Path) -> None:
    subprocess.run(
        [sys.executable, "-m", "tests.integration.test_refusal", str(workspace)],
        check=True,
        cwd=DEMO,
        timeout=60,
    )


if __name__ == "__main__":
    worker(Path(sys.argv[1]))
