"""Phase 2, read-only. Keep raw sections in the current request only."""

from pathlib import Path
from time import monotonic

import docpipe_maestro as dp
from starlette.responses import JSONResponse

from . import config, engine, preflight
from .errors import Failure, classify
from .schemas import AskRequest, RetrieveRequest, result


def search(root: Path, q: RetrieveRequest, start: float) -> JSONResponse:
    availability = preflight.require_embedding()
    state, _, active = engine.status(root)
    if state != "ready":
        raise Failure("setup_required")
    try:
        begin = monotonic()
        sections = dp.retrieve(
            q.question,
            collection=config.COLLECTION,
            persist_dir=root / "store",
            embed_model=config.EMBED,
            local_only=True,
            rerank=False,
            searcher=q.searcher,
            threshold=q.threshold,
            top_k=q.top_k,
            expand_parent=q.expand_parent,
            follow_crossrefs=q.follow_crossrefs,
        )
        elapsed = monotonic() - begin
        if len(sections) > q.top_k:
            raise Failure("internal_error")
        safe = engine.evidence(sections, active, q.expand_parent)
        fields = dict(
            retrieval_seconds=elapsed, evidence=[s.model_dump() for s in safe]
        )
        if isinstance(q, AskRequest):
            return answer(q, sections, fields, start, availability)
        return JSONResponse(result(start, "retrieval_only", **fields))
    finally:
        if engine.status(root)[2] != active:
            raise Failure("unsafe_store")


REFUSAL = "Not found in the provided context."


def answer(
    q: AskRequest,
    sections: list[dp.RetrievedChunk],
    fields: dict[str, object],
    start: float,
    availability: str,
) -> JSONResponse:
    if not q.expand_parent:
        raise Failure("invalid_request")
    try:
        if sections and availability != "present":
            raise Failure("generation_missing")
        messages = dp.build_chat_messages(q.question, sections)
        value = engine.generation(
            dp.answer_detailed(
                messages,
                model=config.GENERATE,
                api_base=config.BASE,
                has_context=bool(sections),
                local_only=True,
                fail_on_truncation=False,
            )
        )
        if not sections:
            if (
                value.text != REFUSAL
                or value.truncated
                or value.elapsed_seconds
                or any(
                    v is not None
                    for v in (
                        value.finish_reason,
                        value.total_tokens,
                        value.completion_tokens,
                        value.prompt_tokens,
                        value.reasoning_tokens,
                    )
                )
            ):
                raise Failure("internal_error")
            outcome = "empty_context_refusal"
        else:
            outcome = (
                "model_reported_not_found"
                if value.text == REFUSAL
                else "generated_answer"
            )
        return JSONResponse(
            result(start, outcome, **fields, generation=value.model_dump())
        )
    except Exception as exc:
        if not sections:
            raise
        error = classify(exc)
        unavailable = error.problem.code in (
            "generation_missing",
            "service_unavailable",
        )
        return JSONResponse(
            result(
                start,
                "generation_unavailable" if unavailable else "generation_failed",
                **fields,
                generation=None,
                error=error.problem.model_dump(),
            ),
            503 if unavailable else 403 if error.status == 403 else 500,
        )
