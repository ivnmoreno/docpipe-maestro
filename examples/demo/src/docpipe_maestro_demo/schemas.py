from time import monotonic
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class Closed(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)


class Problem(Closed):
    code: str
    message: str = Field(min_length=1)
    action: str = Field(min_length=1)


class Envelope(Closed):
    outcome: str
    local_only: Literal[True] = True
    elapsed_seconds: float = Field(ge=0)


def result(start: float, outcome: str, **fields: Any) -> dict[str, Any]:
    return (
        Envelope(outcome=outcome, elapsed_seconds=monotonic() - start).model_dump()
        | fields
    )


class Health(Closed):
    app: Literal["Docpipe Maestro Studio"] = "Docpipe Maestro Studio"
    engine_version: str = Field(min_length=1)
    revision: str | None
    dirty: bool | None
    embed_model: Literal["ollama/nomic-embed-text"] = "ollama/nomic-embed-text"
    generation_model: Literal["ollama/qwen3.5:4b"] = "ollama/qwen3.5:4b"
    pii_policy_enabled: Literal[False] = False


class Preflight(Closed):
    service: Literal["reachable", "unavailable", "invalid", "blocked"]
    embedding: Literal["present", "missing", "unknown"]
    generation: Literal["present", "missing", "unknown"]
    collection_state: Literal[
        "empty", "partial", "ready", "model_mismatch", "unsafe", "unavailable"
    ]
    issues: list[Problem]


class Source(Closed):
    source: str
    doc_version: str = Field(pattern="^[0-9a-f]{12}$")
    profile: Literal["POLICY"]
    size: int = Field(gt=0)
    ingested_at: str
    children: int = Field(gt=0)
    parents: int = Field(gt=0)


class Collection(Closed):
    collection: Literal["demo_policy"]
    embed_model: Literal["ollama/nomic-embed-text"] | None
    embed_dim: int | None = Field(ge=1)
    total_sources: int = Field(ge=0, le=5)
    total_children: int = Field(ge=0)
    total_parents: int = Field(ge=0)
    sources: list[Source]


class SetupRequest(Closed):
    pass


class Ingest(Closed):
    collection: Literal["demo_policy"]
    embed_model: Literal["ollama/nomic-embed-text"]
    ingested: list[str]
    skipped: list[str]
    chunks_written: int = Field(ge=0)
    parents_written: int = Field(ge=0)


class RetrieveRequest(Closed):
    question: str
    searcher: Literal["fts5_hybrid", "default"] = "fts5_hybrid"
    top_k: int = Field(default=5, ge=1, le=10)
    threshold: float | None = Field(default=None, ge=0, le=1)
    expand_parent: bool = True
    follow_crossrefs: bool = True

    @classmethod
    def parse(cls, obj: dict[str, Any]) -> "RetrieveRequest":
        from .errors import Failure

        question = obj.get("question")
        if not isinstance(question, str) or not 1 <= len(question.strip()) <= 2000:
            raise Failure("invalid_request")
        try:
            q = cls.model_validate(
                {
                    "follow_crossrefs": obj.get("expand_parent", True),
                    **obj,
                    "question": question.strip(),
                }
            )
        except (ValueError, OverflowError) as exc:
            raise Failure("invalid_request") from exc
        if not q.expand_parent and q.follow_crossrefs:
            raise Failure("invalid_request")
        return q


class Metadata(Closed):
    type: Literal["child", "parent"]
    source: str
    doc_version: str
    section: str
    clause: str | None
    page: int | None = Field(ge=1)
    chunk_index: int = Field(ge=0)
    embed_model: Literal["ollama/nomic-embed-text"]


class Evidence(Closed):
    id: str
    parent_id: str | None
    text: str = Field(min_length=1)
    score: float = Field(ge=0, le=1)
    metadata: Metadata


class AskRequest(RetrieveRequest):
    @classmethod
    def parse(cls, obj: dict[str, Any]) -> "AskRequest":
        from .errors import Failure

        q = super().parse(obj)
        if not isinstance(q, cls) or not q.expand_parent:
            raise Failure("invalid_request")
        return q


class Generation(Closed):
    model: Literal["ollama/qwen3.5:4b"]
    text: str = Field(min_length=1)
    finish_reason: str | None
    truncated: bool
    prompt_tokens: int | None = Field(ge=0)
    completion_tokens: int | None = Field(ge=0)
    reasoning_tokens: int | None = Field(ge=0)
    total_tokens: int | None = Field(ge=0)
    elapsed_seconds: float = Field(ge=0)
