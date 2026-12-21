# Phase 0 research — Docpipe Maestro Studio

[Intent](intent.md) · [Requirements](spec.md) · [Plan](plan.md)

Reviewed on 2026-12-20. The checked-out revision `d0800358621cb37224c78ed6ddc3cfb7c163a3cb` adds SpecKit tooling to baseline `a556bc766cefc32b1db05c6235deb9db73253a02`. A path comparison found no changes between them in engine source, tests, root dependency files or workflows. Findings below come from static inspection including Python syntax trees and tracked fixture hashes. No import of the engine, installation, model probe, build or acceptance run was required for planning.

## 1. Which engine operations exist?

**Decision.** Import `docpipe_maestro` as `dp` and use the five public callables below. The signatures show the full parameter names and defaults. Constant names are from the checkout. Studio always supplies its own collection, persistence path and applicable models.

```text
ingest(path, *, profile="DEFAULT", collection=DEFAULT_COLLECTION,
       persist_dir=DEFAULT_PERSIST_DIR, embed_model=DEFAULT_EMBED_MODEL,
       force=False, cleaner="default", chunker="default", embedder="default",
       store="default", pii_policy=None, local_only=False) -> IngestResult

status(*, collection=DEFAULT_COLLECTION, persist_dir=DEFAULT_PERSIST_DIR,
       store="default") -> CollectionStatus

retrieve(question, *, collection=DEFAULT_COLLECTION, persist_dir=DEFAULT_PERSIST_DIR,
         embed_model=DEFAULT_EMBED_MODEL, top_k=DEFAULT_TOP_K, threshold=None,
         expand_parent=True, follow_crossrefs=True, embedder="default",
         store="default", searcher="default", rerank=False, reranker="cross_encoder",
         rerank_top_n=DEFAULT_RERANK_TOP_N, local_only=False, where=None)
         -> list[RetrievedChunk]

build_chat_messages(question, sections) -> list[dict[str, str]]

answer_detailed(prompt, *, model=DEFAULT_GENERATION_MODEL, api_base=None,
                has_context=True, temperature=None, max_tokens=None,
                timeout=DEFAULT_REQUEST_TIMEOUT, model_kwargs=None,
                fail_on_truncation=False, pii_policy=None, local_only=False)
                -> GenerationResult
```

**Rationale.** [Exports](../../src/docpipe_maestro/__init__.py), [ingestion and status](../../src/docpipe_maestro/ingest/pipeline.py#L474), [retrieval](../../src/docpipe_maestro/query/retriever.py#L114), [messages](../../src/docpipe_maestro/query/prompts.py#L72), [generation](../../src/docpipe_maestro/query/answer.py#L196) and [shared types](../../src/docpipe_maestro/types.py) agree. Paths accept strings or Path objects. Messages can be passed as a sequence of string mappings. Status takes neither model nor locality arguments. The repository defaults include `.docpipe`, collection `default`, searcher `default`, and locality off. Studio must override those explicitly where applicable. Request timeout defaults to 120 seconds per provider request, with no public end-to-end cancellation facility.

**Alternatives considered.** CLI subprocesses introduce configuration discovery. A copied prompt or independent retrieval pipeline would drift. Import only the published names. Of the exceptions named in the constitution, `EmptyDocumentError`, `IngestionError` and `GenerationError` are absent from this checkout's types and exports. Map the six actual subclasses of `DocpipeError` and its base in [HTTP errors](contracts/http.md). Handle unexpected failures separately. Never classify by parsing exception text.

## 2. What can Studio prove about the store?

**Decision.** Use a dedicated owned store, exclusive process lock, serialized operations and a positive ownership and integrity check before access. Reconcile only through confirmed incremental ingest. Read public status for all displayed counts. Never edit engine files.

**Rationale.** [Discovery](../../src/docpipe_maestro/ingest/pipeline.py#L172) is recursive. A flat private staging directory preserves filename keys. [Classification](../../src/docpipe_maestro/manifest.py#L145) can skip hashes when size and mtime match, so verify all sample bytes independently first. [Ingestion](../../src/docpipe_maestro/ingest/pipeline.py#L585) stages work in memory, then commits per source. Repetition may refresh file hints or sweep orphans. Zero new chunks does not imply byte-identical setup writes. [Status](../../src/docpipe_maestro/ingest/pipeline.py#L1073) reads only the [manifest](../../src/docpipe_maestro/manifest.py#L89). Absence returns empty status even for a directory containing other data. It cannot certify index consistency or enumerate foreign collections.

[Lexical search](../../src/docpipe_maestro/store/lexical.py#L136) opens SQLite read-only. [Chroma](../../src/docpipe_maestro/store/chroma.py#L85) uses a persistent client and get-or-create even on retrieval. Thus semantic read-only queries and unchanged manifest and lexical contents are verifiable. Byte-level immutability of every backend file is unavailable as a public option. Validate known complete stores before access, compare authoritative data before and after and block on unexplained drift. An interrupted or unrecognized store requires review. No automatic repair.

**Alternatives considered.** An empty status alone is insufficient proof of ownership. Direct database inspection by the application, forced replay, sync and hand-built rollback bypass the engine contract. Restrict opaque file checks to ownership, presence and integrity. See [storage states](data-model.md).

## 3. What do the controls and outcomes mean?

**Decision.** Map the browser choices directly, select hybrid explicitly and disable child-only answers. For refusal verification use `???` on a populated healthy hybrid index in addition to a controlled zero-result test.

**Rationale.** [Retriever](../../src/docpipe_maestro/query/retriever.py#L219) validates locality and model compatibility, overfetches children for expansion, applies an inclusive score threshold, then selects deduplicated parents by best child score. [Hybrid](../../src/docpipe_maestro/query/searcher/hybrid.py#L48) checks lexical availability first. It returns an empty list for a question with no alphanumeric characters and otherwise blends dense and lexical ranks. Scores have searcher-specific meanings. [POLICY](../../src/docpipe_maestro/config.py#L29) enables clause preservation and ingest-time cross-references. The query toggle controls [additional cross-document excerpts](../../src/docpipe_maestro/query/retriever.py#L36). Turning it off can leave earlier notes visible.

[Answer preparation](../../src/docpipe_maestro/query/answer.py#L153) validates and guards outbound messages before [the empty-context branch](../../src/docpipe_maestro/query/answer.py#L269). The engine returns `Not found in the provided context.` without a completion, with elapsed generation time 0.0, null token counts and finish reason, and no truncation. The same text with nonempty context comes from the model. The string constant is internal. Use a tested equality check on returned text for classification only.

**Alternatives considered.** A high threshold can still match, a random off-topic question can return evidence and a missing index is an error. A canned refusal or assertion based on displayed timing cannot prove call absence. Use a completion spy and a positive control.

## 4. How can the fixed local destination be enforced?

**Decision.** Establish process settings once before importing dependencies. Reject unsafe inherited endpoint values before any probe. Fix both Ollama settings to `http://127.0.0.1:11434`, remove proxy variables in both cases and set loopback bypass. Keep the two locked model identifiers and explicit generation base. For [Ollama model inventory](https://docs.ollama.com/api/tags) use only the local tags resource, with a bounded nonredirecting client. Require locally provisioned models and a cloud-disabled service for acceptance. Listing a name cannot establish successful inference.

**Rationale.** [Locality validation](../../src/docpipe_maestro/embedder/default.py#L136) accepts more loopback forms than Studio and checks an explicit base ahead of inherited values. Neither ingest nor retrieve accepts `api_base`. [Embedding](../../src/docpipe_maestro/embedder/default.py#L265) uses direct HTTP before LiteLLM loads, with a legacy fallback. After a generation call it can use LiteLLM. Test both paths. Force the local cost map, disable telemetry, environment-file loading and model downloads before imports. The root environment's Chroma 1.5.9 settings reference a relative `.env` in `chromadb/config.py:320`. Resolve trusted paths first, switch once to a validated empty private working directory and test with synthetic file canaries. Avoid reading the user's environment files.

**Unresolved transport capability — blocks acceptance until proven.** Root lock LiteLLM 1.111.0 uses global base precedence in `litellm/main.py:4797,7653`. Its synchronous embedding path uses a shared HTTP handler (`llms/ollama/completion/handler.py:160`, `_lazy_imports.py:101`). The handler defaults to following redirects (`llms/custom_httpx/http_handler.py:1611`). The public engine exposes no common redirect switch. The [documented LiteLLM custom session](https://docs.litellm.ai/docs/completion/http_handler_config) targets other providers and does not establish control over synchronous Ollama requests. The companion resolution is still pending. Before enabling model traffic, prove that a supported configuration of the resolved transports denies redirects on every path, including a redirect to another path on the same origin. Test with isolated loopback doubles and connection observation. Until proven, fail closed. If unavailable, stop for a separate decision on supported transport enforcement. A working preflight, a loopback check or an offline run alone cannot satisfy this requirement.

**Alternatives considered.** No monkeypatch of provider internals, replacement embedder, proxy relay, silent provider substitution or speculative engine argument. Keep the locked architecture. Runtime traffic verification must cover dependencies and the service as well as Studio.

## 5. How should the local browser and server interact?

**Decision.** One Uvicorn worker, synchronous FastAPI handlers, an outer request guard and a nonblocking lock held by the executing thread. A process-lifetime Linux file lock prevents another server using the same store. Use native HTML forms, local ES modules, CSS and same-origin JSON.

**Rationale.** [FastAPI runs synchronous routes in a thread pool](https://fastapi.tiangolo.com/async/#path-operation-functions). One worker does not serialize overlapping calls. Check the exact configured authority and browser origin before data processing, following [OWASP origin verification](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html#checking-the-origin-header). The [content security policy](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy) complements text-only DOM rendering. Browser data is untrusted even on loopback.

**Alternatives considered.** A tab-local busy flag cannot protect the store. A PID file can go stale. Queues, streaming connections, persistent sessions, third-party scripts and Markdown rendering add unnecessary states and trust boundaries.

## 6. How will the checkout remain reproducible?

**Decision.** Use a buildable independent companion project with a [relative editable source](https://docs.astral.sh/uv/concepts/projects/dependencies/#path) for the engine. Resolve and check the companion lock on a clean full-history checkout after commit. Verify interpreter, import location and installed metadata there.

**Rationale.** [Root packaging](../../pyproject.toml) uses Hatch VCS with a fallback and requires Python 3.11.5 or later. A Git tag or fallback value cannot establish the installed version. Wheel and source distribution have explicit inclusion rules. Inspect both built outputs. [Root CI](../../.github/workflows/ci.yml) runs Ruff across the repository, so the companion must also pass those checks. Branch-enabled combined coverage can mask a lower branch-only rate. Check both rates independently.

**Alternatives considered.** Avoid a root workspace, published version pin, global import path, manual lock edits or frozen stale metadata. Python Playwright tests exercise the real browser without adding a frontend build. Deterministic doubles support CI while separate installed-engine and local Ollama runs establish integration and fidelity.
