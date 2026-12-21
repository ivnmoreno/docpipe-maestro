"""Public results are projected explicitly. Never serialize an engine object."""

import math
import re
from datetime import datetime, timedelta
from pathlib import Path

import docpipe_maestro as dp

from . import config, storage
from .errors import Failure
from .fixtures import INVENTORY
from .schemas import Collection, Evidence, Generation, Metadata, Source

HASHES = {Path(path).name: value for path, value in INVENTORY.items()}


def require(condition: bool) -> None:
    if not condition:
        raise Failure("unsafe_store")


def project(raw: dp.CollectionStatus) -> Collection:
    if raw.embed_model not in (config.EMBED, None):
        raise Failure("model_mismatch")
    require(
        (raw.embed_model is not None)
        == bool(raw.sources)
        == (raw.embed_dim is not None)
    )
    files = []
    ids: set[str] = set()
    seen: set[str] = set()
    for s in raw.sources:
        require(s.source in HASHES and s.source not in seen)
        seen.add(s.source)
        require(
            s.embed_model == config.EMBED
            and s.content_hash == "sha256:" + HASHES[s.source]
            and s.doc_version == HASHES[s.source][:12]
        )
        require(
            math.isfinite(s.mtime)
            and datetime.fromisoformat(s.ingested_at).utcoffset() == timedelta(0)
        )
        for item in s.chunk_ids + s.parent_ids:
            require(item not in ids and re.fullmatch("[a-f0-9]{16}", item) is not None)
            ids.add(item)
        files.append(
            Source.model_validate(
                dict(
                    source=s.source,
                    doc_version=s.doc_version,
                    profile=s.profile,
                    size=s.size,
                    ingested_at=s.ingested_at,
                    children=len(s.chunk_ids),
                    parents=len(s.parent_ids),
                )
            )
        )
    require(
        [s.source for s in files] == sorted(seen)
        and raw.total_sources == len(files)
        and raw.total_children == sum(s.children for s in files)
        and raw.total_parents == sum(s.parents for s in files)
    )
    return Collection.model_validate(
        dict(
            collection=raw.collection,
            embed_model=raw.embed_model,
            embed_dim=raw.embed_dim,
            total_sources=raw.total_sources,
            total_children=raw.total_children,
            total_parents=raw.total_parents,
            sources=files,
        )
    )


def read(root: Path) -> tuple[str, Collection, dp.CollectionStatus]:
    try:
        raw = dp.status(collection=config.COLLECTION, persist_dir=root / "store")
    except (OSError, dp.DocpipeError) as exc:
        raise Failure("status_unavailable") from exc
    try:
        view = project(raw)
    except (ValueError, TypeError) as exc:
        raise Failure("unsafe_store") from exc
    return (
        (
            "ready"
            if view.total_sources == 5
            else "partial"
            if view.total_sources
            else "empty"
        ),
        view,
        raw,
    )


def status(root: Path) -> tuple[str, Collection, dp.CollectionStatus]:
    try:
        phase = storage.verify(root)
    except (ValueError, FileNotFoundError) as exc:
        raise Failure("unsafe_store") from exc
    except OSError as exc:
        raise Failure("status_unavailable") from exc
    state, view, raw = read(root)
    require(phase == state)
    return state, view, raw


def evidence(
    chunks: list[dp.RetrievedChunk], active: dp.CollectionStatus, parent: bool
) -> list[Evidence]:
    records = {s.source: s for s in active.sources}
    safe = []
    seen = set()
    for c in chunks:
        metadata = Metadata.model_validate(
            {key: c.metadata.get(key) for key in Metadata.model_fields}
        )
        record = records.get(metadata.source)
        if not record or record.doc_version != metadata.doc_version or c.id in seen:
            raise Failure("unsafe_store")
        seen.add(c.id)
        if parent:
            require(
                metadata.type == "parent"
                and c.parent_id is None
                and c.id in record.parent_ids
            )
        else:
            require(
                metadata.type == "child"
                and c.id in record.chunk_ids
                and c.parent_id in record.parent_ids
            )
        safe.append(
            Evidence(
                id=c.id,
                parent_id=c.parent_id,
                text=c.text,
                metadata=metadata,
                score=c.score,
            )
        )
    return safe


def generation(value: dp.GenerationResult) -> Generation:
    return Generation.model_validate(value, from_attributes=True)
