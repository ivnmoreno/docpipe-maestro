# Implementation Plan: Docpipe Maestro Studio — Interactive Frontend

**Branch**: `016-interactive-frontend` | **Date**: 2026-12-20 | **Spec**: [spec.md](spec.md)

**Status**: Technical design for review. M1 remains in planning. No implementation or gate execution. The transport limitation below must be resolved before enabling model traffic.

## Summary

A local user launches Studio, checks the installed engine and models, confirms indexing of five bundled policy documents, then retrieves complete sections or requests a grounded answer. All browser and HTTP behavior stays in the existing repository's `examples/demo/` companion. A thin adapter invokes only public engine operations. Setup is the sole writer of collection data. Queries use the committed sample and return genuine evidence, including when generation fails.

The [intent](intent.md), [roadmap](../../MILESTONE_ROADMAP.md) and [milestone state](../../MILESTONE_STATE.md) bound M1. No arbitrary documents, settings, uploads, sync, removal, reindex, PII editor, authentication, sessions, streaming, remote services, evaluation UI, audit UI, replay or deployment. No sibling repository, replacement engine, new workspace, release or change to existing governance.

## Technical Context

| Area | Decision |
| --- | --- |
| Language and platform | Linux first, CPython 3.12 companion, HTML5, CSS and JavaScript ES modules. Engine CI retains its full supported matrix. |
| Primary dependencies | Independent uv project and environment, Hatchling src-layout package, FastAPI with strict Pydantic v2 projections, Uvicorn, checked-out docpipe-maestro. Standard library for locking, fixture validation and bounded inventory access. Resolve real versions in the companion lock. |
| Project type | Single-user, same-origin local browser application. No Node build, CDN, agent framework, extra service or root dependency changes. |
| Storage | `examples/demo/.demo-data/store/`, collection `demo_policy`. Only the engine manages its manifest, lexical index and vector store. Separate private working and staging paths. |
| Testing | Ruff format, lint and security, strict Mypy, pytest and pytest-cov, HTTP client and schema checks, Python Playwright, real engine and local Ollama. Two independent coverage reports. |
| Performance goals | Health and UI independent of model work. Inventory deadline 2 seconds. Show pending state before network work and measure real durations. No promised generation latency. Measure peak usage on the 16 GB CPU-only target. |
| Constraints | Bind `127.0.0.1:8766`, validated port override only. One worker, no reload. Fixed Ollama `http://127.0.0.1:11434`, `ollama/nomic-embed-text`, `ollama/qwen3.5:4b`, local_only true. No external runtime traffic. |
| Scale and scope | Two views, six JSON operations, five documents, one owner and one engine operation at a time. 16 KiB bodies, 1–2,000 character questions and at most ten ordered results. |

## Constitution Check

[Constitution v1.4.0](../../.specify/memory/constitution.md) governs both reviews. The initial gate admits research. The post-design review checks the proposed boundaries. It does not certify runtime compliance.

| Principle | Before Phase 0 | After Phase 1 design |
| --- | --- | --- |
| I. Scope discipline | Host behavior belongs in a consuming application. | Preserved. Only the companion owns UI, HTTP and lifecycle. No core additions or private imports. Inspect both distributions. |
| II. Two phases | Explicit setup writes. Query reads committed content. | Preserved at the application boundary. Separate modules and serialized calls. Prove unchanged manifest, lexical contents and source identities. Reject any logical mutation. |
| III. Library purity | Server owns settings. No engine config discovery or user secrets. | Preserved. Fixed parameters, isolated working directory, environment-only provider policy and no browser credentials. Check dependency file access. |
| IV. Search small, return big | Engine matches children and returns deduplicated parents. | Preserved. Child inspection is explicit. Ask requires parent expansion in both browser and service. |
| V. Exception preservation | Preserve complete evidence and both mandatory safety gates. | Preserved. Text remains intact through emphasis and prompt construction. Review the leave exception and run reverse and PII suites independently. |
| VI. Provider agnosticism and local-first default | Only the consuming app selects fixed local models. | Conditional on transport proof. Reject unsafe configuration before calls. Prove redirect denial and proxy bypass with isolated doubles before live tests. Require offline proof before acceptance. No exception granted. |
| VII. Structured correctness | Reuse POLICY, cross-references and canonical results. | Preserved. Source keys and content remain exact. Explicit projections retain order, nullable fields and returned notes. No custom chunking, ranking or prompt templates. |

**Gate decision.** No constitutional waiver. Implementation still requires control-plane approval. After approval, a blocked feasibility decision stops the affected operations and M1 acceptance. Independent UI work and deterministic tests may continue on the denied paths with isolated test inputs. Report the exact limitation. Never modify core to bypass it.

## Project Structure

### Documentation (this feature)

| Path under `specs/016-interactive-frontend/` | Role |
| --- | --- |
| [plan.md](plan.md) | Architecture, constitutional review and traceability |
| [tasks.md](tasks.md) | Dependency order, independent story checks and requirement coverage |
| [research.md](research.md) | Source-verified signatures, decisions, alternatives and limitations |
| [data-model.md](data-model.md) | Canonical fixture hashes, ownership, lifecycle and projections |
| [contracts/openapi.yaml](contracts/openapi.yaml) | Machine-readable requests, success and error variants |
| [contracts/http.md](contracts/http.md) | HTTP semantics, validation order, readiness and failure mapping |
| [contracts/ui.md](contracts/ui.md) | Components, navigation, interaction and accessibility |
| [quickstart.md](quickstart.md) | Future validation procedure and evidence required for review |

### Source Code (repository root)

Proposed layout only. No application files are produced during planning.

```text
examples/demo/
├── pyproject.toml, uv.lock, .gitignore, README.md
├── src/docpipe_maestro_demo/
│   ├── __init__.py, __main__.py, config.py    launch and immutable settings
│   ├── app.py, security.py, errors.py         HTTP, guards and normalized errors
│   ├── operations.py, storage.py              two locks and path/ownership checks
│   ├── preflight.py, schemas.py, engine.py    readiness and public result projections
│   ├── fixtures.py, setup.py                  reviewed inventory, staging and Phase 1 ingestion
│   └── query.py                               Phase 2 retrieval and buffered answer
├── site/
│   ├── index.html, styles.css
│   └── main.js, state.js, api.js, dashboard.js, query.js, results.js
├── scripts/verify.py, scripts/review_bundle.py  deterministic checks and packaging
├── reports/                                   ignored local evidence, never served
├── tests/                                     conftest.py, support/, contract/, integration/, browser/
└── .demo-data/, .venv/                        private, ignored, never served
.github/workflows/demo-ci.yml                  new companion-only checks
```

**Structure decision.** Package only the companion Python namespace in its own project. Use the editable checkout to locate adjacent site resources and the five existing fixtures. No second repository, workspace registration or core package inclusion. Keep root source, tests, pyproject, lock, existing CI and release workflows, prior specifications, constitution, SpecKit integration and milestone records unchanged.

## Implementation design

### Launch and dependency boundary

- Declare the unpinned engine dependency with `[tool.uv.sources]` entry `docpipe-maestro = { path = "../..", editable = true }`. Keep dev tools and browser tooling companion-local. Resolve with uv, verify after commit against a clean full-history checkout and fail on unexpected sources, stale locks or metadata drift. Never fall back to a published engine. A future release pin is outside M1.
- Use a standard-library bootstrap with no dependency work in package initialization. Establish trusted paths from the verified module location, validate the inherited environment, reserve the private root and acquire the instance lock. Switch once to a clean private working directory before importing dependencies. If a safe working directory or exclusive lock cannot be established, fail startup without opening the store. Reject symlinked roots and wrong interpreter, import location or project. Ignore generated environment, data, temporary files, reports, caches and screenshots via the companion ignore file. Keep logs free of untrusted data.
- Accept `--port` as a decimal integer in 1024–65535, excluding the fixed Ollama port 11434 to prevent self-probes. Default to 8766. No host override, port discovery or process termination. Bind once and pass the retained socket to Uvicorn to avoid a check-then-bind race. On conflict report the occupied port and suggest another, then exit cleanly. Disable proxy headers, reload, debug, raw access logs, unnecessary docs and additional workers.
- Record actual installed distribution metadata and check it against the public version. Read revision and dirty/clean state from the target checkout only, with bounded local Git calls that return no filenames to the browser. Unknown stays null. No tag-based version assumption.
- Before importing dependencies validate inherited Ollama endpoints and isolate the process environment. No dotenv discovery, model auto-install, remote fallback, tracing exporters or external cost maps. Force `LITELLM_LOCAL_MODEL_COST_MAP=true`, disable anonymous telemetry, bypass proxies and verify the actual lock. Unsafe configuration leaves health and safe diagnostic views available while model access is blocked.

### Request, storage and concurrency boundaries

The outer guard applies the [transport rules](contracts/http.md) before framework parsing. Validate the running authority and origin, cap the byte stream and strictly decode submitted objects. Use explicit response allowlists and fixed error messages. Expose only the listed UI files. Exercise protections on real loopback requests as well as in-process tests.

Use Linux nonblocking exclusive `flock` on a verified stable private file descriptor for the whole instance lifetime. A second owner fails before store use even on another port. Acquire it before any engine access. Within that process use one nonblocking thread lock around each complete synchronous operation including preflight, status, staging, ingestion, retrieval, generation and result projection. Nested work uses the already-held lock. Health and assets are independent. Validation errors need no lock. On overlap return 409 immediately. Release in the executing thread's finally path after the underlying call exits. Drain work before releasing instance ownership on shutdown. Disconnects and browser timeouts do not unlock or promise cancellation.

Use the reviewed fixture inventory prepared at T002 for both public status checks and setup. Follow the [ownership state machine](data-model.md#store-transitions). Fail closed on an unmarked store, path escape, unexpected structure, foreign collection or incompatible model. Never initialize on a read. Empty status alone is insufficient proof that an occupied directory is safe. Validate actual state before each operation and after failures.

### Public engine call sequence

The names below denote fixed values. `store_path` is the absolute companion store path, `collection` is demo_policy, `embedding` and `generation` are the configured model identifiers, and `base` is the fixed Ollama address. See [verified signatures](research.md).

| Trigger | Required public operation | Result handling |
| --- | --- | --- |
| Dashboard, preflight or operation readiness | `dp.status(collection=collection, persist_dir=store_path)` | Use actual sorted source records, version and aggregate counts. No model needed. Distinguish invalid status from empty. |
| Confirmed setup only | `dp.ingest(stage, profile="POLICY", collection=collection, persist_dir=store_path, embed_model=embedding, force=False, local_only=True)` | Validate all five inputs before calling. Report returned indexed and skipped lists and write counts. Refresh status before releasing the lock. Preserve per-source commits on failure. |
| Retrieve or fresh Ask | `dp.retrieve(question, collection=collection, persist_dir=store_path, embed_model=embedding, searcher=searcher, top_k=top_k, threshold=threshold, expand_parent=expand_parent, follow_crossrefs=follow_crossrefs, rerank=False, local_only=True)` | Forward exactly the validated options. No filters, custom ranking, writes, enrichment or resorting by Studio. Stop here for Retrieve. |
| Ask after retrieval | `dp.build_chat_messages(question, sections)` | Keep original engine objects and order. Never accept browser evidence or reconstruct prompts from display records. |
| Ask with empty sections or available generation | `dp.answer_detailed(messages, model=generation, api_base=base, has_context=bool(sections), local_only=True, fail_on_truncation=False)` | Empty evidence still invokes the real guarded refusal. Otherwise distinguish an exact model-reported absence from a generated answer. Preserve nulls and truncation. |

The default engine PII policy remains unset for these public synthetic fixtures. For nonempty evidence, a missing generation model yields a partial error without calling completion. A failed generation never discards valid evidence. No successful response is synthesized from exceptions. Only the engine builds prompts, performs retrieval, expands parents, embeds and generates.

### Browser and failure handling

Build the [browser contract](contracts/ui.md) as a small same-origin shell. The dashboard owns collection inspection and a cancelable setup confirmation. Query owns typed and suggested questions, controls, full evidence and a distinct answer panel. Browser state is ephemeral. Track request identity, invalidate stale results and sequence dependent reads. Keep pending, busy, offline, empty, partial and failed states distinct. Provide text-only rendering, keyboard focus management, live announcements and narrow-screen layouts. No persistent chat or HTML interpretation.

### Verification order and stop conditions

1. **G1 transport, T001–T009.** Resolve the actual companion environment first. Run the [isolated transport matrix](quickstart.md#feasibility-decisions) with synthetic data. Bind a passing configuration to the exact reviewed lock digest, installed versions and supported controls. Block model traffic on drift, missing evidence or unsafe inherited settings. A report, request or environment flag cannot unlock traffic.
2. **G2 persistence, T010–T012.** Characterize the resolved backend on disposable fixtures before setting file-integrity rules. Record the evidence required by the [storage model](data-model.md#store-transitions). Unexplained changes or uncertain ownership block real store use. Never adopt an existing store. G2 may run after a blocked G1 assessment inside the isolated test boundary.
3. **Independent development, T013–T075.** Keep one writer. Verify guards and ownership with standalone harnesses before starting the server. With G1 blocked, return blocked service status without probing. With G2 blocked, return unavailable collection status without opening the store. Retain the safe shell and use controlled inputs only in tests. No runtime doubles.
4. **Acceptance, T076–T095.** Require the complete engine and companion gates in [quickstart](quickstart.md). Reconfirm G1 and G2 on the committed lock in a fresh CI checkout. Establish external-network denial with loopback allowed before any live model work. Keep it active through restart verification. Follow the [live fidelity decision](quickstart.md#live-answer-review) before submitting sanitized evidence in `examples/demo/reports/review_bundle.zip`. Only the control plane may accept M1.

**Material limitations.** `local_only` does not enforce redirect policy. The inspected dependency has a redirect-enabled default and embedding lacks a public base argument. The resolved transport must demonstrate no redirects across direct, fallback and post-generation calls. If no supported setting exists, stop before enabling live traffic. The engine exposes manifest status and logical query operations without a physical read-only vector mode or a whole-store audit. Verify trusted ownership and unchanged authoritative data. Stop on logical mutation or unverifiable safety. Do not patch internals or silently change architecture. See [research](research.md) for precise evidence.

## Requirement-to-acceptance traceability

Each row names the proof required in addition to the [mandatory intent gates](intent.md#acceptance-criteria-mandatory-m1-gates). All gates remain pending. US numbers correspond to the [five stories](spec.md).

| Gate | Requirements and outcomes | Acceptance evidence |
| --- | --- | --- |
| AC-01 | US1 · FR-001, FR-002 · SC-001 | Clean Linux launch, actual environment, alternate port, conflict, working-directory independence and no unrelated writes |
| AC-02 | FR-001, FR-008 · Scope, Principles I–VII | Protected diff, unchanged declarations, isolated wheel and sdist, API and purity, CI matrix, full suite, reverse, PII, ≥80% coverage and no release |
| AC-03 | US1, US3 · FR-002, FR-003, FR-004, FR-011 · SC-001 | Missing service and individual models, mismatched and unreadable stores, verified zeros, retrieval without generation |
| AC-04 | US2 · FR-005, FR-006, FR-007, FR-008 · SC-002 | Confirmation and cancel, five exact hashes, real counts, repeat skips, partial failure and restart |
| AC-05 | US3, US4 · FR-009, FR-010, FR-011, FR-012, FR-014 · SC-003 | Both searchers, direct parameter checks, fragments, ordered text, no vectors, recorded live leave answer and fidelity review |
| AC-06 | US4 · FR-012, FR-013, FR-014, FR-020 · SC-004 | Empty evidence spy, positive control, two distinct refusals, nullable usage, truncation and preserved partial evidence |
| AC-07 | US2, US5 · FR-007, FR-008, FR-016 · SC-006 | Competing tabs and processes, disconnect and restart, no conversation, manifest and lexical comparisons |
| AC-08 | US5 · FR-006, FR-008, FR-009, FR-017, FR-018, FR-019, FR-020 · SC-007 | Path, validation, browser injection, origin, locality, redirect, canary and blocked-network results |
| AC-09 | US1–US5 · FR-001–FR-020 · FR-015 and SC-005 for keyboard and responsive behavior · SC-001–SC-007 | Companion checks, full suite, ≥80% coverage, browser journeys, accessibility, actual integration and live acceptance |
| AC-10 | FR-001, FR-002, FR-015, FR-017, FR-020 · SC-001–SC-007 | Tested README, security and limitations, real screenshot if available and per-gate evidence archive |
