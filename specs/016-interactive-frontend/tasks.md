---
description: "Dependency-ordered M1 tasks for Docpipe Maestro Studio"
---

# Tasks: Docpipe Maestro Studio — Interactive Frontend

**Feature** `016-interactive-frontend` · **Milestone** M1 · **Status** Implementation authorized. Controlled verification is separate from live acceptance. The local G1 matrix and G2 lifecycle checks passed for the unchanged companion lock. Live operations remain blocked pending dependency security and verified hosted evidence. The remediation bundle preserves the original review archive separately.

**Input** [Intent](intent.md), [specification](spec.md), [plan](plan.md), [research](research.md), [data model](data-model.md), [OpenAPI](contracts/openapi.yaml), [HTTP rules](contracts/http.md), [UI contract](contracts/ui.md) and [quickstart](quickstart.md). Apply the control-plane feasibility decisions below before relying on any runtime assumptions.

## Format and execution rules

- IDs give the default execution order. `[P]` identifies independent work in the same group once its prerequisites are ready. Keep a single repository writer. Run only isolated checks or read-only work concurrently. Story labels refer to the five stories in the specification.
- **Deterministic** means Python, shell, uv or CI performs mechanical work, including preparation, configuration, checks and packaging. **Engineering** means behavior, integration, security or test design. **Review** means resolving a semantic failure or evaluating evidence. Never spend a coding-agent turn to substitute for a deterministic check.
- Write each story's tests first. Run the new tests to establish the expected failing behavior before implementing it, then rerun the slice and retained regressions. Use companion-owned test helpers and doubles with the five read-only canonical inputs. An unrelated error such as a missing dependency leaves the test unverified.
- Completing a feasibility **assessment** records its decision. Only a documented pass opens the protected operation. Missing evidence counts as blocked. No mock-only acceptance, fabricated output, skipped safety checks or silent downgrades.
- Save sanitized evidence for the same reviewed revision and lock, including commands, versions, pass/fail counts and limitations. Recheck affected tasks after any change. Never mark M1 passed here.

## Path conventions

Paths are repository-relative. All application files, tests, scripts, private data and local reports stay under `examples/demo/`. The sole new workflow is `.github/workflows/demo-ci.yml`. Root CI files and source references are read-only inputs. Use only this checkout and authorized CI runners. No sibling access, additional repository, release, upload, external provider, new milestone or tooling change.

Each linked `Entity.field` identifies an exact [data model](data-model.md) definition. The engine table lists fields under the named engine type. `Source` is the response projection, distinct from `SourceRecord`. `Envelope` and `Timing` group top-level fields. Internal fields validate inputs and exclusions. Only the closed [wire schemas](contracts/openapi.yaml) may leave the server.

## Constitution Check

Apply [constitution v1.4.0](../../.specify/memory/constitution.md) to every task. Recheck these boundaries before implementation and when collecting acceptance evidence.

| Principle | Required boundary and evidence |
| --- | --- |
| I. Scope discipline | Consume only public engine exports. Preserve protected files and verify both root distributions. |
| II. Two phases | Only confirmed setup may ingest. Prove query invariants against the resolved store before finalizing enforcement. |
| III. Library purity | Keep settings and policy in the companion, isolate imports and exclude secrets, credential inputs and user configuration. |
| IV. Search small, return big | Delegate matching, ranking and parent deduplication. Allow fragments for inspection only. |
| V. Exception preservation | Preserve complete text, check Clause 1.1 and require reverse and PII suites independently. |
| VI. Local-first providers | Fixed local models and destination, verified transport and a real network-blocked run. No waiver for an unsupported control. |
| VII. Structured correctness | Use POLICY, exact source identities, engine cross-references and canonical projections. No duplicate pipeline. |

## Phase 1: Setup — environment and transport feasibility

**Goal** Establish the actual companion environment and make the first technical decision before any live operations. All feasibility probes use synthetic data in isolated processes with external networking denied and controlled loopback listeners. Never redirect a probe to a running user service.

- [X] T001 Deterministic — Capture the branch, revision, existing worktree changes, protected-file hashes, Python and uv inventory following `specs/016-interactive-frontend/quickstart.md` §1. Verify the project and feature pointer without reading secrets or touching other checkouts.
- [X] T002 Deterministic — Scaffold the planned directories, empty `examples/demo/src/docpipe_maestro_demo/__init__.py`, `examples/demo/README.md` and `examples/demo/.gitignore` with private runtime, environment, temporary, cache, test, coverage and review outputs excluded. Create the fixed [reviewed inventory](data-model.md#canonical-input-inventory) in `examples/demo/src/docpipe_maestro_demo/fixtures.py` before any receipt or status work. Store only the reviewed relative paths and expected hashes. Do not copy sample contents or open user files.
- [X] T003 Deterministic — Configure `examples/demo/pyproject.toml` for independent CPython 3.12 uv/Hatchling, editable unpinned `docpipe-maestro` at `../..`, FastAPI, Pydantic v2, Uvicorn, test and schema tooling, Playwright, Ruff, strict Mypy and branch-enabled pytest coverage. No shared workspace.
- [X] T004 Deterministic — Generate and check `examples/demo/uv.lock`, sync the isolated dev environment and prepare Chromium separately from runtime. Verify interpreter prefix, engine import location via module discovery and installed metadata without importing model dependencies. Record the lock digest and installed ChromaDB, LiteLLM and HTTP transport versions. Fail resolution on substitution or drift. Never infer versions from the root lock.
- [X] T005 Engineering — Build `examples/demo/tests/support/loopback.py` with isolated fixed-port Ollama responses, synthetic payloads, a second instrumented loopback port, same-origin target, proxy canary and an externally addressed sentinel inside a network-denied test boundary. Verify observation with positive controls. No forwarding or real external connections.
- [X] T006 Engineering — Define `examples/demo/tests/integration/test_transport.py` against the resolved public engine. Exercise cold direct embedding in a clean process, a controlled legacy 404 with “page not found” triggering fallback, generation and embedding after generation. Prove each path was reached. Cross every path with normal responses and 301/302/303/307/308 redirects to same-origin, different-port and external targets. Detect attempted hops even when the network blocks them.
- [X] T007 Engineering — Establish the pre-import policy in `examples/demo/src/docpipe_maestro_demo/config.py`. Reject unsafe inherited OLLAMA_HOST and OLLAMA_API_BASE before calls, fix both to `http://127.0.0.1:11434`, remove upper/lowercase proxies, set loopback bypass, local cost map and no telemetry, downloads, tracing or dotenv loading. Use only supported controls of resolved dependencies. Deny model operations by default on unverified configurations. Bind any supported enforcement to the verified versions and settings, with no request or environment bypass. Keep dependency imports inside an isolated clean working directory from the first probe. Record an explicit blocked state if inherited settings fail validation.
- [X] T008 Deterministic — Run `examples/demo/tests/integration/test_transport.py` under independently verified network isolation. Record per-path versions, targets, response statuses, hop and connection counts, DNS, proxy, telemetry, loading and file canaries in `examples/demo/reports/transport.json`. Include wrong-port and remote inherited endpoints and prove rejection precedes traffic.
- [X] T009 Review — Decide **G1 transport** from `examples/demo/reports/transport.json` against FR-017. Require supported enforcement on all four paths. Verify no followed redirects, proxy use, unauthorized connection attempts, downloads, telemetry or canary leaks. Report any exact failing library, version, path, control and observation. Record blocked if unsupported or unproven. Bind any passing decision to the exact reviewed lock digest, installed versions and supported controls in `examples/demo/src/docpipe_maestro_demo/config.py`. Treat mismatches as blocked. Runtime must not trust a report file or a caller flag.

**Checkpoint G1.** Only a pass for the active dependency set permits subsequent live model traffic. Never patch engine or provider internals, introduce a proxy, replace the engine, disable checks or weaken FR-017. No engine embedding base keyword exists. Use server-owned environment settings and explicit generation base. A blocked decision permits the isolated work below. Repeat T004–T009 after dependency or transport changes. At acceptance, check the committed lock and supported controls without regenerating either.

## Phase 2: Foundational — persistence feasibility and shared guards

**Goal** Observe the real backend lifecycle first. Provide a safe, testable foundation even when live traffic is blocked.

- [X] T010 Engineering — Build `examples/demo/tests/integration/test_store_lifecycle.py` with the actual resolved ChromaDB, public engine, disposable owned directories and synthetic embeddings from controlled local test services. Compare first ingest, repeat, idle open/close, status, both searches, answer with controlled generation, failures and process restart. Take quiescent snapshots around each operation separately. Follow [G2 evidence](data-model.md#store-transitions). Keep the harness independent of later app code and shared fixtures.
- [X] T011 Deterministic — Run `examples/demo/tests/integration/test_store_lifecycle.py` and save `examples/demo/reports/persistence.json`. Compare manifest and lexical digests, lexical records, source versions, child and parent IDs, logical collection content and counts. Use public status and read-only test observations on isolated snapshots. Record backend file churn separately from logical changes.
- [X] T012 Review — Decide **G2 persistence** in `examples/demo/reports/persistence.json`. Classify only demonstrated backend housekeeping using idle controls. Require unchanged authoritative manifest, lexical records, versions, identities and logical collection data during queries. Block real store access on logical drift, uncertain ownership or unexplained changes. Never update a receipt during a query to accept a changed file. Record permitted maintenance patterns, measurement method and exact backend version. Reject unmeasurable drift.
- [X] T013 Engineering — Prepare `examples/demo/tests/conftest.py` with isolated roots, synthetic file/secret canaries, real public result objects, test-only injection at companion boundaries, an HTTP schema checker and Playwright fixtures. Keep cold transport processes free of premature LiteLLM imports. Never import root test helpers.
- [X] T014 [P] Engineering — Write `examples/demo/tests/contract/test_boundary.py` with a minimal test-only ASGI downstream and synthetic errors for authority, Origin, peer, body limits, static access, response headers, exception mapping and input-free diagnostics against `specs/016-interactive-frontend/contracts/http.md`.
- [X] T015 [P] Engineering — Write `examples/demo/tests/integration/test_ownership.py` for simultaneous initialization, path-component links, unsafe modes, foreign entries, occupied unmarked directories, bad receipts, missing backing files, two independent lock holders without starting Studio and contention until the synchronous worker exits.
- [X] T016 Engineering — Implement `examples/demo/src/docpipe_maestro_demo/errors.py` and shared closed envelopes in `examples/demo/src/docpipe_maestro_demo/schemas.py` per [normalized errors](contracts/http.md#normalized-errors) using [`Envelope.outcome`](data-model.md#installation-and-readiness), [`Envelope.local_only`](data-model.md#installation-and-readiness), [`Timing.elapsed_seconds`](data-model.md#installation-and-readiness), [`Problem.code`](data-model.md#installation-and-readiness), [`Problem.message`](data-model.md#installation-and-readiness), [`Problem.action`](data-model.md#installation-and-readiness). Map the six exported subclasses, DocpipeError and unexpected failures by type. Suppress default echoes, raw inputs, paths, tracebacks and credentials in all diagnostics.
- [X] T017 Engineering — Implement the outer guard in `examples/demo/src/docpipe_maestro_demo/security.py` per [transport order](contracts/http.md#transport-and-validation-order). Check exact bound Host and effective Origin, loopback peer, cross-site metadata and methods before routing. Cap declared and streamed bytes before a single strict JSON decode. Apply CSP and security headers, disable CORS, redirects, debug/docs and unsafe static access.
- [X] T018 Engineering — Implement `examples/demo/src/docpipe_maestro_demo/operations.py` with a stable no-follow process-lifetime exclusive Linux flock and a nonblocking thread lock around each full engine operation through projection and cleanup. Return busy on overlap, drain on shutdown and release only after actual return. Keep health and static assets independent.
- [X] T019 Engineering — Implement `examples/demo/src/docpipe_maestro_demo/storage.py` for private root reservation, no-follow traversal, permissions, exclusive first use and atomic [ownership receipt](data-model.md#ownership-receipt) under the instance lock. Use the T002 inventory and enforce [`Owner.version`](data-model.md#ownership-receipt), [`Owner.collection`](data-model.md#ownership-receipt), [`Owner.inventory_version`](data-model.md#ownership-receipt), [`Owner.phase`](data-model.md#ownership-receipt), [`Owner.files`](data-model.md#ownership-receipt), [`Owner.digests`](data-model.md#ownership-receipt). Enable backend integrity rules only after G2 passes. Otherwise deny store access. Reserve the private root and acquire the lock before importing dependencies or inspecting store contents. Never silently adopt, repair, reset, delete or overwrite a pre-existing store.
- [X] T020 Deterministic — Run `examples/demo/tests/contract/test_boundary.py` and `examples/demo/tests/integration/test_ownership.py` on the isolated foundation. Verify both denial paths with unavailable gate evidence and record any backend-dependent checks still blocked. Use the guard harness and independent lock holders. Full server launch and middleware wiring are tested after the application exists.

**Checkpoint G2.** A verified persistence decision precedes final file-integrity enforcement. A public status response alone cannot prove vector health. Retain the receipt and both locks even if the backend performs ordinary maintenance. Reassess after backend changes. With G2 blocked, use isolated test fixtures and a truthful unavailable state for the shell. No access to an existing application store.

## Phase 3: User Story 1 — Check readiness before indexing (Priority: P1) · MVP

**Goal** Launch the local application and make Dashboard useful without indexing or running a model.

**Independent test** Start with a stopped service and empty owned destination. Exercise missing models, invalid inventory, inaccessible status and port conflicts. Verify real identity, recovery actions and no implicit setup.

### Tests for User Story 1

- [X] T021 [P] [US1] Engineering — Write `examples/demo/tests/contract/test_dashboard.py` for GET `/api/v1/health`, GET `/api/v1/preflight` and GET `/api/v1/collection`, closed responses, independent statuses, blocked configuration, mismatch and unknown versus measured zero.
- [X] T022 [P] [US1] Engineering — Write `examples/demo/tests/integration/test_launch.py` for working-directory independence, wrong interpreter or import location, dirty and unknown revisions, port validation and contention, tags, redirects, deadlines, invalid inventory, no automatic model work and no reading synthetic user files.
- [X] T023 [P] [US1] Engineering — Write `examples/demo/tests/browser/test_dashboard.py` for launch, live/local identity, independent PII indicator, dashboard navigation, mobile layout, loading, refresh, model outages, setup guidance and no stale or invented totals.

### Implementation for User Story 1

- [X] T024 [US1] Engineering — Define identity and readiness models in `examples/demo/src/docpipe_maestro_demo/schemas.py` from [`Health.app`](data-model.md#installation-and-readiness), [`Health.engine_version`](data-model.md#installation-and-readiness), [`Health.revision`](data-model.md#installation-and-readiness), [`Health.dirty`](data-model.md#installation-and-readiness), [`Health.embed_model`](data-model.md#installation-and-readiness), [`Health.generation_model`](data-model.md#installation-and-readiness), [`Envelope.local_only`](data-model.md#installation-and-readiness), [`Health.pii_policy_enabled`](data-model.md#installation-and-readiness), [`Preflight.service`](data-model.md#installation-and-readiness), [`Preflight.embedding`](data-model.md#installation-and-readiness), [`Preflight.generation`](data-model.md#installation-and-readiness) and [`Preflight.collection_state`](data-model.md#installation-and-readiness), [`Preflight.issues`](data-model.md#installation-and-readiness). Use the [preflight wire fields](contracts/openapi.yaml).
- [X] T025 [US1] Engineering — Implement verified public `dp.status` collection projection in `examples/demo/src/docpipe_maestro_demo/engine.py` using [`CollectionStatus.collection`](data-model.md#engine-results-and-projections), [`CollectionStatus.embed_model`](data-model.md#engine-results-and-projections), [`CollectionStatus.embed_dim`](data-model.md#engine-results-and-projections), [`CollectionStatus.total_sources`](data-model.md#engine-results-and-projections), [`CollectionStatus.total_children`](data-model.md#engine-results-and-projections), [`CollectionStatus.total_parents`](data-model.md#engine-results-and-projections), [`CollectionStatus.sources`](data-model.md#engine-results-and-projections). Check totals, availability and compatibility independently from models. Never open an untrusted destination.
- [X] T026 [US1] Engineering — Add per-source validation, derivation and projection in `examples/demo/src/docpipe_maestro_demo/engine.py` against [`SourceRecord.source`](data-model.md#engine-results-and-projections), [`SourceRecord.doc_version`](data-model.md#engine-results-and-projections), [`SourceRecord.profile`](data-model.md#engine-results-and-projections), [`SourceRecord.size`](data-model.md#engine-results-and-projections), [`SourceRecord.ingested_at`](data-model.md#engine-results-and-projections), [`SourceRecord.content_hash`](data-model.md#engine-results-and-projections), [`SourceRecord.chunk_ids`](data-model.md#engine-results-and-projections), [`SourceRecord.parent_ids`](data-model.md#engine-results-and-projections), [`SourceRecord.embed_model`](data-model.md#engine-results-and-projections), [`SourceRecord.mtime`](data-model.md#engine-results-and-projections), [`Source.children`](data-model.md#engine-results-and-projections), [`Source.parents`](data-model.md#engine-results-and-projections). Use the T002 inventory. Enforce the exclusion rules before returning any response. Suppress unsafe or incoherent records.
- [X] T027 [US1] Engineering — Implement `examples/demo/src/docpipe_maestro_demo/preflight.py` using the contract's bounded `GET /api/tags` probe, explicit model and tag checks, independent status and actionable issues. Use only `ollama/nomic-embed-text` and `ollama/qwen3.5:4b`, no redirects, retries, downloads or proxies. Block unsafe or unverified traffic before probing. Verify the probe itself against the three T006 redirect targets with an instrumented isolated service.
- [X] T028 [US1] Engineering — Implement `examples/demo/src/docpipe_maestro_demo/__main__.py` with pre-import environment and project checks, trusted absolute paths, private working directory, exclusive lock, installed version and bounded Git identity. Bind once to `127.0.0.1:8766` with only the validated port override. Pass the retained socket to single-worker Uvicorn, with no reload, forwarded headers or raw access logs. Leave occupied ports untouched.
- [X] T029 [US1] Engineering — Wire the three synchronous GET handlers and exact asset allowlist in `examples/demo/src/docpipe_maestro_demo/app.py`. Enforce T016–T019 before requests. Keep health lightweight. Sequence gated reads without nested acquisition. Use FastAPI with disabled auto-docs and no directory mounts.
- [X] T030 [US1] Engineering — Build the semantic HTML5 shell in `examples/demo/site/index.html` and responsive `examples/demo/site/styles.css` per [UI structure](contracts/ui.md#navigation-and-visual-structure). Include skip navigation, local identity, status regions, clear hierarchy, visible focus, contrast and reduced motion. Show only functional actions.
- [X] T031 [US1] Engineering — Implement fixed same-origin JSON access in `examples/demo/site/api.js` and in-memory state in `examples/demo/site/state.js`. Validate success and error variants, reject redirects, sequence requests, ignore stale responses and prohibit persisted history, automatic POST retries and secrets.
- [X] T032 [US1] Engineering — Connect navigation, current heading and focus in `examples/demo/site/main.js` and render readiness, separate privacy indicators, real totals and corrective actions in `examples/demo/site/dashboard.js`. Fetch health independently and sequence preflight then status. Remove stale metrics on failure.
- [X] T033 [US1] Deterministic — Run T021–T023 and repeat T014 boundary assertions against the actual T029 handlers and served assets following `specs/016-interactive-frontend/quickstart.md` §4 with real launch, port conflict, controlled missing-service and missing-model cases. Verify accurate identity, blocked states and real zero counts on a verified empty store. Record pending live cases explicitly.

**Checkpoint** The first usable increment is a local readiness Dashboard. It remains navigable with the service offline.

## Phase 4: User Story 2 — Initialize and inspect the sample (Priority: P1)

**Goal** Make setup an explicit, reversible choice before indexing and show what actually committed.

**Independent test** From an empty private destination, cancel, confirm, repeat and restart. Compare the five sources and versions. Simulate an interrupted operation separately and verify safe recovery without fabricated success.

### Tests for User Story 2

- [X] T034 [P] [US2] Engineering — Write `examples/demo/tests/contract/test_setup.py` for POST `/api/v1/setup`, empty-object-only input, strict origin, refreshed collection response, repeat summary, unavailable dependency, setup conflicts and sanitized failures.
- [X] T035 [P] [US2] Engineering — Write `examples/demo/tests/integration/test_setup.py` for public ingest on disposable stores, inventory tampering including identical size and mtime, missing files, extra staged files, links, interrupted per-source commits, verified partial retry, unchanged repeat and restart.
- [X] T036 [P] [US2] Engineering — Write `examples/demo/tests/browser/test_setup.py` for confirmation and cancel, focus return, duplicate prevention, success and failed refresh, status inspection and no implicit setup via startup, navigation or attempted queries.

### Implementation for User Story 2

- [X] T037 [US2] Deterministic — Verify the T002 implementation of the reviewed [canonical input inventory](data-model.md#canonical-input-inventory) in `examples/demo/src/docpipe_maestro_demo/fixtures.py`. Compare each of the five tracked paths and SHA-256 values with Git and disk using Python or shell. Stop on divergence. Never regenerate expected hashes from unchecked inputs.
- [X] T038 [US2] Engineering — Define SetupRequest and the closed setup result in `examples/demo/src/docpipe_maestro_demo/schemas.py`, implementing [`IngestResult.collection`](data-model.md#engine-results-and-projections), [`IngestResult.embed_model`](data-model.md#engine-results-and-projections), [`IngestResult.ingested`](data-model.md#engine-results-and-projections), [`IngestResult.skipped`](data-model.md#engine-results-and-projections), [`IngestResult.chunks_written`](data-model.md#engine-results-and-projections), [`IngestResult.parents_written`](data-model.md#engine-results-and-projections) and the [setup response](contracts/openapi.yaml). Cross-check the summary against the validated source set.
- [X] T039 [US2] Engineering — Complete verified setup transitions in `examples/demo/src/docpipe_maestro_demo/storage.py` after G2 passes, following the [store transitions](data-model.md#store-transitions). Recheck ownership, receipt, model, inventory, backing files and status before writing. Distinguish partial, mismatch, unreadable and unsafe states. Record in-progress and committed state atomically without adopting unexplained files.
- [X] T040 [US2] Engineering — Implement deterministic sample staging in `examples/demo/src/docpipe_maestro_demo/setup.py` using T037, descriptor-based path checks, independent byte validation and a fresh private flat stage. Revalidate exact basenames and bytes and clean only this operation's temporary files after it exits.
- [X] T041 [US2] Engineering — Implement the confirmed Phase 1 operation in `examples/demo/src/docpipe_maestro_demo/setup.py` using [the public call sequence](plan.md#public-engine-call-sequence). Under the operation lock check embedding readiness, call incremental POLICY `dp.ingest` only for `demo_policy` at `examples/demo/.demo-data/store/` with local_only enabled, and refresh verified status even after failure when safe. Preserve per-source commits. No sync, force, reindex or generation dependency.
- [X] T042 [US2] Engineering — Connect the gated setup POST in `examples/demo/src/docpipe_maestro_demo/app.py`. Return actual run counts and current status only on verified success. Map partial failure to a safe error. Keep parameters and file locations server-owned.
- [X] T043 [US2] Engineering — Implement the [Dashboard workflow](contracts/ui.md#dashboard) in `examples/demo/site/index.html` and `examples/demo/site/dashboard.js`. Show the five filenames, POLICY, separate destination and repeat behavior. Require confirmation, send exactly one request, preserve failure guidance on refresh and expose per-source details and Go to Query.
- [X] T044 [US2] Deterministic — Run the T034–T036 contract, integration and browser files including `examples/demo/tests/integration/test_setup.py` with actual engine and isolated provider. Verify cancel produces no writes, one setup indexes five, repeat skips all with zero new child or parent writes reported, partial failures preserve prior commits, and restart restores the same versions and counts.

**Checkpoint** Collection inspection is independently usable without a generation model. The real Ollama walkthrough remains mandatory.

## Phase 5: User Story 3 — Find the rule and its exception (Priority: P1)

**Goal** Search committed documents and inspect full, ordered evidence independently of generation.

**Independent test** Use a prepared, verified sample with generation unavailable. Execute the suggested question with both searchers, compare fragments with complete sections and verify Clause 1.1 contains both the annual allowance and its exception.

### Tests for User Story 3

- [X] T045 [P] [US3] Engineering — Write `examples/demo/tests/contract/test_retrieve.py` for POST `/api/v1/retrieve`, every boundary and omission in [query input](contracts/http.md#query-input), conflicting expansion options, numeric token forms, unknown keys, missing collection, ordered full results and forbidden vector fields.
- [X] T046 [P] [US3] Engineering — Write `examples/demo/tests/integration/test_retrieval.py` to check direct argument mapping, both searchers, parent and child mode, cross-references, empty versus failed search, no generation calls or writes and real evidence identity against engine results.
- [X] T047 [P] [US3] Engineering — Write `examples/demo/tests/browser/test_evidence.py` for the leave suggestion, typed questions, controls and help, disabled actions, empty, loading and error states, preserved exception text, cross-reference notes, hostile strings and accessible full-text inspection.

### Implementation for User Story 3

- [X] T048 [US3] Engineering — Define shared strict input validation in `examples/demo/src/docpipe_maestro_demo/schemas.py` from [`RetrieveRequest.question`](data-model.md#question-lifecycle), [`RetrieveRequest.searcher`](data-model.md#question-lifecycle), [`RetrieveRequest.top_k`](data-model.md#question-lifecycle), [`RetrieveRequest.threshold`](data-model.md#question-lifecycle), [`RetrieveRequest.expand_parent`](data-model.md#question-lifecycle), [`RetrieveRequest.follow_crossrefs`](data-model.md#question-lifecycle) via [canonical HTTP rules](contracts/http.md#query-input). Apply trimming, defaults, token and combination checks before execution. Refuse alternate paths, models, filters and kwargs.
- [X] T049 [US3] Engineering — Project evidence in `examples/demo/src/docpipe_maestro_demo/engine.py` from [`RetrievedChunk.id`](data-model.md#engine-results-and-projections), [`RetrievedChunk.text`](data-model.md#engine-results-and-projections), [`RetrievedChunk.parent_id`](data-model.md#engine-results-and-projections), [`RetrievedChunk.metadata`](data-model.md#engine-results-and-projections), [`RetrievedChunk.vector`](data-model.md#engine-results-and-projections), [`RetrievedChunk.score`](data-model.md#engine-results-and-projections). Use an explicit allowlist, enforce parent/child linkage and retain the original ordered objects separately for Ask.
- [X] T050 [US3] Engineering — Validate and project [`ChunkMetadata.type`](data-model.md#engine-results-and-projections), [`ChunkMetadata.source`](data-model.md#engine-results-and-projections), [`ChunkMetadata.doc_version`](data-model.md#engine-results-and-projections), [`ChunkMetadata.section`](data-model.md#engine-results-and-projections), [`ChunkMetadata.clause`](data-model.md#engine-results-and-projections), [`ChunkMetadata.page`](data-model.md#engine-results-and-projections), [`ChunkMetadata.chunk_index`](data-model.md#engine-results-and-projections), [`ChunkMetadata.embed_model`](data-model.md#engine-results-and-projections) in `examples/demo/src/docpipe_maestro_demo/engine.py` against the active committed source records. Preserve actual cross-reference text.
- [X] T051 [US3] Engineering — Implement Phase 2 search in `examples/demo/src/docpipe_maestro_demo/query.py`. Recheck readiness under the gate, pass the validated controls directly to `dp.retrieve` with the fixed store, embedding model, local_only enabled and reranking off. Capture [`Timing.retrieval_seconds`](data-model.md#installation-and-readiness). Do not ingest, re-sort, enrich, call completion or require generation.
- [X] T052 [US3] Engineering — Connect the guarded retrieve endpoint in `examples/demo/src/docpipe_maestro_demo/app.py` to return retrieval_only with complete evidence and measured times. Distinguish successful empty results from setup, service and retrieval errors.
- [X] T053 [US3] Engineering — Build the [Query form](contracts/ui.md#query) in `examples/demo/site/index.html` and `examples/demo/site/query.js` with the exact suggested question, typed input, searcher and options, child inspection and prior cross-reference restoration. Explain child threshold, final result limit, ranking versus confidence and retained ingest-time notes.
- [X] T054 [US3] Engineering — Render ordered full evidence in `examples/demo/site/results.js` and `examples/demo/site/styles.css`. Use safe text nodes and semantic marks for all five [exception markers](contracts/ui.md#safe-rendering-and-accessibility-checks), preserving exact wording. Show provenance, type, score, elapsed times and optional details. Clear results on edits.
- [X] T055 [US3] Deterministic — Run `examples/demo/tests/integration/test_retrieval.py` and the corresponding T045 and T047 contract and browser files. Compare controls, order and text to public results, zero completion calls, no vectors and unchanged committed data. Reserve actual ranking and leave fidelity proof for the live run.

**Checkpoint** Users can inspect evidence without the generation model. Engine responses remain the source of truth for result order and text.

## Phase 6: User Story 4 — Check a live answer against its evidence (Priority: P1)

**Goal** Make the answer, supporting context and any reason for refusal or failure independently inspectable.

**Independent test** Ask against a prepared collection. Verify genuine empty retrieval with the generation model missing, a nonempty model-reported absence, generation failure and a truncated result. Compare a real local answer with the policy when authorized by both gates.

### Tests for User Story 4

- [X] T056 [P] [US4] Engineering — Write `examples/demo/tests/contract/test_ask.py` for POST `/api/v1/ask` and every [Ask decision](contracts/http.md#decision-table-for-ask). Reject child-only, supplied evidence and generation parameters. Check closed success, refusal, ordinary failure and evidence-bearing partial responses.
- [X] T057 [P] [US4] Engineering — Write `examples/demo/tests/integration/test_refusal.py` using real message building and detailed generation. In a separate process observe public `litellm.completion` calls with a test-only counting observer without replacing engine or provider functions. Use real populated hybrid retrieval for `???`, a disclosed controlled empty case, and nonempty parents with a controlled loopback response containing identical refusal text. Verify guards run first.
- [X] T058 [P] [US4] Engineering — Write `examples/demo/tests/browser/test_answers.py` for separate actions, real evidence visibility, current question association, partial errors, missing versus zero metrics, truncated output, unavailable generation and literal untrusted model text.

### Implementation for User Story 4

- [X] T059 [US4] Engineering — Extend the shared input model in `examples/demo/src/docpipe_maestro_demo/schemas.py` with [`AskRequest.question`](data-model.md#question-lifecycle), [`AskRequest.searcher`](data-model.md#question-lifecycle), [`AskRequest.top_k`](data-model.md#question-lifecycle), [`AskRequest.threshold`](data-model.md#question-lifecycle), [`AskRequest.expand_parent`](data-model.md#question-lifecycle), [`AskRequest.follow_crossrefs`](data-model.md#question-lifecycle) per [AskRequest](contracts/openapi.yaml). Enforce full sections at both request and validated evidence boundaries.
- [X] T060 [US4] Engineering — Project [`GenerationResult.text`](data-model.md#engine-results-and-projections), [`GenerationResult.model`](data-model.md#engine-results-and-projections), [`GenerationResult.finish_reason`](data-model.md#engine-results-and-projections), [`GenerationResult.truncated`](data-model.md#engine-results-and-projections), [`GenerationResult.prompt_tokens`](data-model.md#engine-results-and-projections), [`GenerationResult.completion_tokens`](data-model.md#engine-results-and-projections), [`GenerationResult.reasoning_tokens`](data-model.md#engine-results-and-projections), [`GenerationResult.total_tokens`](data-model.md#engine-results-and-projections), [`GenerationResult.elapsed_seconds`](data-model.md#engine-results-and-projections) in `examples/demo/src/docpipe_maestro_demo/engine.py`. Preserve the returned values through all three success schemas. Never infer a provider call count from timing.
- [X] T061 [US4] Engineering — Implement fresh retrieval and buffered Ask in `examples/demo/src/docpipe_maestro_demo/query.py` under one lock. Pass the original ordered sections to `dp.build_chat_messages`, then use `dp.answer_detailed` with fixed generation model and base, `has_context=bool(sections)`, local_only enabled and truncation reporting. Always invoke the guarded empty branch after successful empty retrieval. Check generation availability only for nonempty evidence.
- [X] T062 [US4] Engineering — Route Ask in `examples/demo/src/docpipe_maestro_demo/app.py` using `examples/demo/src/docpipe_maestro_demo/errors.py`. Distinguish generated_answer, empty_context_refusal and model_reported_not_found by actual evidence and returned text. Retain safe ordered evidence on generation_unavailable and generation_failed with the contracted non-success status. Never convert retrieval or guard failures into an absence.
- [X] T063 [US4] Engineering — Connect Generate answer in `examples/demo/site/query.js` and render the separate buffered answer panel in `examples/demo/site/results.js`. Prevent fragment generation, keep Ask available for possible empty refusal without generation readiness, show outcome, metadata, truncation and recovery alongside evidence. Keep citations literal and ordinal labels tied to context order.
- [X] T064 [US4] Deterministic — Run `examples/demo/tests/integration/test_refusal.py`. Prove genuine empty results before Ask, exact “Not found in the provided context.”, zero completions for retrieve and empty Ask even without a generation model, and one observed completion for the nonempty same-text control. Record the mechanism and inspect the contract's Refusal fields.
- [X] T065 [US4] Deterministic — Run `examples/demo/tests/contract/test_ask.py` and `examples/demo/tests/browser/test_answers.py` together with retrieval regressions. Confirm all six user outcomes, including successful retrieval alone, nulls, truncation, actionable partial failures, evidence preservation and no stale or scripted answer.

**Checkpoint** The controlled branch tests establish behavior. Acceptance still requires the live answer and independent fidelity review.

## Phase 7: User Story 5 — Use Studio safely across interruptions (Priority: P2, mandatory)

**Goal** Preserve one owner and one operation across interruptions. Make all workflows safe and usable by keyboard on narrow and wide screens.

**Independent test** Exercise a prepared installation from two tabs and two processes. Disconnect mid-call, try again, restart and inspect committed data. Complete the browser workflow without a pointer and check malicious-looking content stays inert.

### Tests for User Story 5

- [X] T066 [P] [US5] Engineering — Write `examples/demo/tests/contract/test_recovery.py` for all six endpoints under contention, missing or malformed responses, safe typed failures and unsupported routes. Verify actual error bodies against OpenAPI including security and busy responses.
- [X] T067 [P] [US5] Engineering — Write `examples/demo/tests/integration/test_concurrency.py` with real sockets and processes, synchronized slow operations, disconnect, concurrent requests, independent health, second owner on another port, graceful shutdown, restart and unchanged logical snapshots.
- [X] T068 [P] [US5] Engineering — Write `examples/demo/tests/integration/test_security.py` for Host, Origin, peer, proxy headers, malformed, duplicate and chunked inputs, 16,384 versus 16,385 bytes, hidden files, path swaps, symlinks, external attempts and secret canaries in responses, stderr and logs.
- [X] T069 [P] [US5] Engineering — Write `examples/demo/tests/browser/test_recovery.py` for busy and offline retries, disconnect, stale requests, navigation history, hostile question/source/evidence/answer text, reduced motion, keyboard flow, zoom, touch and responsive layouts.

### Implementation for User Story 5

- [X] T070 [US5] Engineering — Integrate graceful draining and interruption handling in `examples/demo/src/docpipe_maestro_demo/operations.py` and `examples/demo/src/docpipe_maestro_demo/app.py`. Keep both locks through actual worker exit, even with client abandonment. Reject overlap immediately while keeping health available.
- [X] T071 [US5] Engineering — Integrate startup, failure and restart reconciliation in `examples/demo/src/docpipe_maestro_demo/storage.py` using the G2 evidence. Refuse unverifiable interruption states and unexplained drift without modifying evidence. Confirm queries never write receipts or authoritative data.
- [X] T072 [US5] Engineering — Complete end-to-end safe failures in `examples/demo/src/docpipe_maestro_demo/security.py` and `examples/demo/src/docpipe_maestro_demo/errors.py`. Cover pre-dispatch, framework, dependency and operation exceptions. Emit allowlisted diagnostics and recovery actions without inferring credential failures from arbitrary text.
- [X] T073 [US5] Engineering — Implement cross-view pending, busy, offline and recovery transitions in `examples/demo/site/state.js`, `examples/demo/site/api.js` and `examples/demo/site/main.js`. Protect request snapshots, discard late responses, clear restored sessions, support manual refresh and never promise cancellation on disconnect.
- [X] T074 [US5] Engineering — Complete accessible interaction and layout in `examples/demo/site/index.html` and `examples/demo/site/styles.css` per [accessibility checks](contracts/ui.md#safe-rendering-and-accessibility-checks). Ensure labels, keyboard reachability, announcements, focus return, non-color status, wrapping, touch and reduced motion throughout both views.
- [X] T075 [US5] Deterministic — Execute T066–T069 plus `examples/demo/tests/integration/test_ownership.py` and security regressions. Record real lock behavior, unchanged snapshots, inert DOM text, canary absence and keyboard completion at 320, 390, 768 and 1280 CSS pixels, 200% zoom and reduced motion. Verify no persisted chat or stale evidence. Preserve the interrupted tab's unknown outcome until a manual refresh.

**Checkpoint** Security controls apply from first launch. This slice verifies recovery across the whole application and is mandatory regardless of priority.

## Phase 8: Polish & Cross-Cutting Concerns — final verification and evidence

**Goal** Reproduce the reviewed installation, run all required checks and deliver auditable results without promoting the milestone. Use [quickstart](quickstart.md) for commands, scope and expected results.

- [X] T076 Deterministic — Configure `.github/workflows/demo-ci.yml` as a new companion-only Linux job with full history and tags, independent locked setup, Chromium preparation, isolated loopback doubles, quality checks, contract validation, real-engine integration, browser E2E and separate coverage artifacts. Leave all existing jobs unchanged.
- [X] T077 Deterministic — Prepare `examples/demo/scripts/verify.py` for reproducible lock, API signature, public import, protected-path, archive membership, direct dependency and coverage comparisons. Write machine-readable results only under `examples/demo/reports/`. No root test helper imports or modifications.
- [X] T078 Deterministic — Prepare `examples/demo/scripts/review_bundle.py` with sorted allowlisted inputs, stable metadata, checksums, secret and path exclusions and a per-gate evidence index. Reject unlisted files and identify missing or failed proof.
- [ ] T079 Deterministic — Recheck `examples/demo/uv.lock` without regeneration after commit on a clean full-history Linux CI checkout. Repeat T004 verification, G1 and G2 against the installed versions. Use controlled services only in this step. Launch the documented command from root and companion working directories, verify revision and dirty handling, occupied and alternate port, absent Ollama, model readiness cases and no unintended writes.
- [X] T080 Deterministic — Run companion Ruff formatting, lint, security for src and scripts, and strict Mypy over src, scripts and tests per `examples/demo/pyproject.toml`. Validate `specs/016-interactive-frontend/contracts/openapi.yaml` and actual response/status variants, including HTTP-only rules.
- [X] T081 Deterministic — Run the complete companion pytest suite including real engine integration and Python Playwright, with branch instrumentation per quickstart §2. Save `examples/demo/reports/companion-coverage.json` and `examples/demo/reports/companion-tests.xml`. Require zero failures and both overall and independently calculated branch coverage ≥80%, with a positive branch denominator.
- [X] T082 Deterministic — Audit the T081 JUnit output in `examples/demo/reports/companion-tests.xml` for the five browser files and actual Chromium execution against the server. Require all Dashboard, setup, retrieval, answer, validation, outage, XSS, interruption, keyboard and responsive cases to be collected and pass without skips. Retain sanitized browser results separately from live evidence. Rerun a focused case only to diagnose failure.
- [X] T083 Deterministic — Run unchanged root `.github/workflows/ci.yml` quality matrix for Python 3.11, 3.12 and 3.13 per quickstart §3, including lock check, all extras, Ruff format, lint and security, strict Mypy and explicit `tests/test_api_stability.py` and `tests/test_library_purity.py`.
- [X] T084 Deterministic — Run root `pytest -m reverse -v` and `pytest -m pii -v` as separate mandatory gates under `pyproject.toml` on each matrix interpreter. Preserve collected and passed counts and require both suites to execute successfully.
- [X] T085 Deterministic — Run the complete root pytest suite with no exclusions and branch measurement as configured in `pyproject.toml` on every matrix interpreter. Preserve separate engine reports, verify zero failures, overall ≥80% and independently check covered_branches / num_branches ≥80% with nonzero denominator. Never pool engine and companion coverage.
- [ ] T086 Deterministic — Require remaining unchanged CI evidence from `.github/workflows/ci.yml` and `.github/workflows/evalforge.yml` including applicable PR commit checks, minimal-core and missing extras, locked dependency audit, macOS and Windows smoke with safety and full offline suites, and deterministic offline EvalForge. No optional live evaluation or release job.
- [X] T087 Deterministic — Execute the packaging job in `.github/workflows/ci.yml` including fresh wheel and sdist build, strict Twine, isolated installs, CLI identity/help, version and public export checks. Inspect both archives and normalized METADATA and PKG-INFO against root declarations using `examples/demo/scripts/verify.py`. Reject demo assets, sources, runtime files or added dependencies.
- [ ] T088 Deterministic — After T079 confirms both gate passes on the active lock, verify independently enforced external-network denial with loopback allowed for Studio, browser and a dedicated cloud-disabled Ollama with both models already present. Record isolation controls and baseline observations in `examples/demo/reports/offline.json`. Keep denial and DNS, connection, proxy, telemetry, download and file observation active until the post-restart comparisons finish. No live run without verified isolation. Use only a prepared local model service. A browser or uv offline flag alone is insufficient.
- [ ] T089 Deterministic — Follow quickstart §§4–5 on the actual installed companion with Playwright and local Ollama. Capture cancel, explicit five-file setup, unchanged repeat, genuine summaries and restart. Take the pre-query snapshot now. Record source and chunk identities, both retrieval methods, controls, fragments, evidence and vector exclusion in `examples/demo/reports/live.json`. Demonstrate retrieval without generation using an isolated embedding-only service state. Never remove user models.
- [ ] T090 Deterministic — Continue the isolated live browser run using both models. Capture the canonical leave question, actual ordered context and answer, provenance, truncation and timing in `examples/demo/reports/answer.json`. Retrieve again after generation. Exercise the real hybrid `???` empty result and refusal separately, retaining the zero-call and positive-control evidence from T064.
- [ ] T091 Deterministic — Compare pre-query and post-query snapshots plus a fresh restart with no intervening setup using `examples/demo/scripts/verify.py`. Require T012 invariants, no unauthorized writes, no external attempts and no leaked canaries. Include real UI screenshots when available. Record model and browser versions, observed limits and peak memory on the 16 GB CPU-only target in `examples/demo/reports/offline.json`.
- [ ] T092 Review — Compare the captured live answer and displayed evidence against `tests/fixtures/policy_corpus/hr_leave_policy.md` Section 1 Clause 1.1. Record fidelity of 20 days and the initial 90-day exclusion, attribution and discrepancies in `examples/demo/reports/fidelity.md`. Preserve the actual answer unchanged. If the rule or exclusion is missing or misstated, attribution is unsupported or the response introduces unsupported claims, record the discrepancy and withhold AC-05 pending control-plane review. Never replace or selectively discard a failed result.
- [X] T093 Deterministic — Complete `examples/demo/README.md` from the verified commands and results. Document prerequisites, independent preparation, launch and port, explicit setup, tested workflow, locality versus PII policy, recovery, limits and verification scope. Include a sanitized real UI screenshot if available. Avoid unsupported isolation or compliance claims.
- [X] T094 Deterministic — Run `examples/demo/scripts/verify.py` for final tracked and untracked scope, comparing engine and workflows with the engine baseline and SpecKit, constitution and earlier features with the reviewed tooling revision in quickstart §3. Confirm no release tag. Recheck the documented commands and rerun affected gates against the final revision.
- [ ] T095 Deterministic — Run `examples/demo/scripts/review_bundle.py` to produce and inspect `examples/demo/reports/review_bundle.zip` per quickstart §7. Check every AC row for commands, exit codes, hashes, versions, test and coverage reports, real evidence, failures and limitations. Exclude secrets, environment dumps, private paths, raw logs, runtime data and user submissions. Deliver to control-plane review without changing milestone status.

## Dependencies & Execution Order

### Phase dependencies

| Work | Prerequisites and permitted progress |
| --- | --- |
| Setup | T001 → T002 → T003 → T004 → T005–T009. The first technical gate covers the actual companion lock and its transport behavior. No live operations on unknown or failed G1. |
| Foundation | After the G1 assessment, T010 → T011 → T012 assesses persistence using isolated synthetic traffic. T013 → T014/T015 → T016–T020 establishes fail-closed defaults. T005–T012 use standalone harnesses and disposable test roots. Complete this shared baseline before story integration. |
| Story integration | T020 → US1 → US2 → US3 → US4 → US5 is the recommended sequence for a working UI. US5 is mandatory. Independently testable views and fixtures can proceed as detailed below. |
| Real store | G2 pass → complete the backend-specific portion of T019 → T025–T026 verified status → T039 setup transitions → real ingestion and query integration. Without verified G2, block store access and final integrity decisions. Never adopt a foreign store. |
| Live operation | G1 and G2 passes on the active lock plus T079 recheck and T088 isolation → T089 → T090 → T091 → T092. Never infer transport safety from the absence of successful external connections. |
| Final evidence | All stories feed T076–T087. Prepare mechanical checks early if helpful. Run eligible checks even if another gate fails. T093–T095 require the verified workflow for a complete submission. Missing evidence remains visibly blocked. |

### User story dependencies

- **US1** depends only on the common shell prerequisites. Test service-down and blocked views without a live provider. Use the actual public status for verified collection states.
- **US2** integrates with US1's Dashboard and status adapter. Test against a fresh owned destination without the Query UI. G2 governs real persistence.
- **US3** reuses US1 navigation, identity and readiness. A test-prepared indexed sample removes the need to run US2 through the browser first. Production samples come only from confirmed US2.
- **US4** depends on the US3 search adapter and evidence renderer. Its tests can start with a prepared collection and controlled provider outcomes. Always retrieve afresh on Ask.
- **US5** builds on the foundation locks and guards. Exercise contention and hostile input independently. Final browser recovery needs the integrated US1–US4 views.

### Within each story

Complete the test definitions before implementing their behavior. Build projections before operations, operations before handlers, then integrate the UI and verify. Use the checkpoint to distinguish a working isolated slice from a passed acceptance gate. Never mark blocked backend work complete to advance the UI.

If G1 is blocked, retain the denied model path and continue isolated lifecycle probes, fixture preparation, UI and deterministic tests. Preflight reports blocked model access without sending a probe. No real Ollama work occurs before T088. If G2 is blocked, retain the unavailable-store path and defer T039, backend integration and live acceptance. Test-only injection may exercise views under either block. In particular T030–T032, T043, T053–T054, T063 and T073–T074 can use the reviewed contracts without model traffic. Rejoin the normal sequence once the missing proof is obtained. No runtime double, client flag or operator bypass is permitted.

### Parallel opportunities and examples

Each row is one independent group of test definitions with disjoint files. The indicated prerequisites must be available first. Keep edits sequential under the single-writer rule. Concurrent test execution requires separate working data, ports, network isolation and coverage outputs. Never overlap two writers or contend for the fixed service port outside an intentional contention test.

| Group | Independent tasks | Prerequisite | Example |
| --- | --- | --- | --- |
| Foundation | T014, T015 | T013 | HTTP boundary and ownership checks |
| US1 | T021, T022, T023 | T020 | Dashboard response, launch process and navigation checks |
| US2 | T034, T035, T036 | US1 shell or isolated contract fixtures | Setup response, file integrity and dialog behavior |
| US3 | T045, T046, T047 | Prepared test sample and Query contract | Payload boundaries, retrieval semantics and evidence rendering |
| US4 | T056, T057, T058 | Search adapter or test-prepared results | Ask outcomes, refusal observation and answer panel |
| US5 | T066, T067, T068, T069 | Shared guards and appropriate story fixtures | Failure contract, process contention, hostile inputs and keyboard recovery |

## Requirement and acceptance traceability

Implementation IDs identify where behavior or enabling controls are built. Verification IDs identify tests, executions and evidence reviews. The gate rows are cumulative. Controlled tests supplement real integration and live evidence. The [specification](spec.md) and [mandatory gates](intent.md#acceptance-criteria-mandatory-m1-gates) remain the acceptance authority.

| Requirement | Implementation | Verification |
| --- | --- | --- |
| FR-001 Launch | T002, T003, T028, T029 | T033, T079 |
| FR-002 Identity and privacy | T024, T028, T032 | T033, T079 |
| FR-003 Readiness | T024, T025, T027, T029, T032 | T033, T079, T089 |
| FR-004 Accurate status | T025, T026, T032, T043 | T033, T044, T089 |
| FR-005 Confirmed setup only | T041, T042, T043 | T044, T082, T089 |
| FR-006 Canonical files | T002, T037, T040 | T044, T075, T089 |
| FR-007 Incremental setup | T038, T039, T041, T042 | T044, T089, T091 |
| FR-008 Storage isolation | T002, T018, T019, T039, T040, T071 | T011, T012, T020, T044, T075, T091, T094 |
| FR-009 Input and choices | T048, T051, T053, T059, T063 | T055, T065, T089 |
| FR-010 Search semantics | T048, T053, T059, T063 | T055, T065, T089 |
| FR-011 Ordered evidence | T049, T050, T051, T052, T054 | T055, T064, T089, T092 |
| FR-012 Grounded generation | T061, T062, T063 | T065, T090, T092 |
| FR-013 Refusal and partial failure | T061, T062, T063 | T064, T065, T090 |
| FR-014 Accurate projections | T016, T025, T026, T038, T049, T050, T051, T060, T063 | T033, T044, T055, T065, T080, T090 |
| FR-015 Accessible interaction | T030, T032, T043, T053, T054, T063, T073, T074 | T075, T082, T089, T090 |
| FR-016 Isolation through interruption | T018, T019, T031, T070, T071, T073 | T011, T020, T075, T091 |
| FR-017 Local-only transport | T003, T005, T007, T027, T028, T041, T051, T061 | T004, T008, T009, T079, T088, T089, T090, T091 |
| FR-018 Request validation | T017, T029, T038, T048, T059 | T020, T033, T044, T055, T065, T075, T080 |
| FR-019 Safe rendering and assets | T017, T029, T031, T054, T063, T072 | T020, T075, T082, T091 |
| FR-020 Safe errors | T016, T031, T042, T052, T062, T072, T073 | T020, T033, T044, T055, T065, T075, T080 |

| Success criterion | Implementation | Verification |
| --- | --- | --- |
| SC-001 Start and recover | T003, T024, T027, T028, T029, T032 | T033, T079, T089 |
| SC-002 Five sources and durable repeat | T002, T037, T038, T039, T040, T041, T042, T043 | T044, T089, T091 |
| SC-003 Rule and exception | T051, T053, T054, T061, T063 | T055, T089, T090, T092 |
| SC-004 Six distinct outcomes | T052, T061, T062, T063 | T055, T064, T065, T090 |
| SC-005 Accessible completion | T030, T043, T053, T054, T063, T073, T074 | T075, T082, T089, T090 |
| SC-006 One owner, unchanged queries | T018, T019, T070, T071, T073 | T011, T012, T020, T075, T091 |
| SC-007 Offline safety | T007, T017, T019, T027, T028, T054, T072 | T008, T009, T075, T088, T089, T090, T091 |

| Mandatory M1 gate | Implementation | Verification |
| --- | --- | --- |
| AC-01 Clean launch | T002, T003, T028, T029, T076 | T004, T022, T033, T079 |
| AC-02 Engine and package integrity | T002, T003, T076, T077 | T001, T083, T084, T085, T086, T087, T094 |
| AC-03 Dashboard and degraded operation | T024, T025, T026, T027, T032, T051 | T021, T023, T033, T055, T079, T089 |
| AC-04 Explicit sample lifecycle | T002, T019, T037, T038, T039, T040, T041, T042, T043 | T034, T035, T036, T044, T089, T091 |
| AC-05 Live evidence and answer | T048, T049, T050, T051, T053, T054, T061, T063 | T045, T046, T047, T055, T089, T090, T092 |
| AC-06 Refusal and partial errors | T057, T059, T060, T061, T062, T063 | T056, T058, T064, T065, T090 |
| AC-07 Exclusive and read-only operation | T018, T019, T039, T070, T071 | T010, T011, T012, T015, T020, T044, T067, T075, T091 |
| AC-08 Security and offline runtime | T005, T007, T017, T019, T027, T048, T054, T072 | T006, T008, T009, T014, T068, T075, T088, T089, T090, T091 |
| AC-09 Companion quality | T013, T069, T074, T076, T077 | T066, T079, T080, T081, T082, T089, T090, T091 |
| AC-10 Documentation and evidence | T077, T078, T093 | T092, T094, T095 |

## Implementation Strategy

**MVP first.** After separate authorization, establish the controlled environment and shared safeguards, then demonstrate US1 with an unavailable service. Require real status before showing totals. This is the first usable review increment.

**Incremental delivery.** Add confirmed sample setup, independent search and evidence inspection, then grounded answers. Verify recovery across all views and complete the full acceptance sequence. An isolated UI demonstration cannot replace any real-operation proof.

**Review boundary.** Only the control plane can accept M1. If any gate is blocked, report its exact cause, affected tasks and missing evidence. Preserve the current artifacts and continue only the independent work permitted above.

## M1 remediation record · 2026-12-21

These results apply to the working tree at `9078592f5df6ab34069d8e0c71ef150bbdf42973`. All 85 earlier completions and AC-01 through AC-10 are preserved. T083 and T087 have new local verification evidence. Eight tasks remain open. Assessment success does not confer live or milestone acceptance.

### E001 · Controlled transport

- Verified the installed LiteLLM 1.114.2, HTTPX 0.29.0 and httpcore 1.0.9. The engine's cold client uses `http.client`. The legacy 404 path imports LiteLLM on demand. Ollama embedding and model inspection use its module-level client. Generation uses a separate cached handler. Both synchronous handlers select `litellm.sync_transport` in `llms/custom_httpx/http_handler.py`, lines 2124–2149. Configuring an OpenAI session alone would miss these clients.
- The companion uses a one-shot [Python import hook](https://docs.python.org/3.12/library/importlib.html) to apply that setting after package initialization and before the first caller receives it. An eager import would bypass cold dispatch. The [HTTPX transport](https://www.python-httpx.org/advanced/transports/) restricts POSTs to the three fixed Ollama paths, rejects credential headers and closes 3xx responses before redirect handling. Preloaded clients, forced IPv4 overrides and lock or transport version drift cannot establish this configuration. No engine edit, provider patch or intermediary service is required.
- The first invalid inherited endpoint remains a denial after environment cleanup. The launch path retains the diagnostic shell. Both ingestion and query require readiness, which also blocks inventory traffic. There is no approved live build. A report, environment flag or digest cannot grant permission.
- Local evidence in `examples/demo/reports/transport.json` covers 16 fresh workers and 64 cases. Normal operations succeeded. All 60 redirect responses failed closed across cold ingestion, real 404 fallback, generation and retrieval after successful generation. The original 45 violations fell to zero. The three listener controls, denied TEST-NET-1 control, native traces and Python audit events showed no unauthorized connection, hop, proxy, DNS, download, telemetry or canary access. Four additional inherited endpoint probes made no IP connections. Synthetic responses are confined to tests.
- G2 in `reports/persistence.json` passed again for ChromaDB 1.5.9, with unchanged logical snapshots and only the previously measured SQLite bookkeeping. Receipt, lock, serialization and integrity enforcement are unchanged.

### E004 · Proposal requiring separate authorization

Both locks still contain orjson 3.13.0. The four unsuppressed findings are [PYSEC-2026-4403](https://osv.dev/vulnerability/PYSEC-2026-4403), [4404](https://osv.dev/vulnerability/PYSEC-2026-4404), [4405](https://osv.dev/vulnerability/PYSEC-2026-4405) and [4406](https://osv.dev/vulnerability/PYSEC-2026-4406). No fixed orjson release was identified in the reviewed metadata.

1. Prefer an upstream dependency graph that works for ordinary pip users. Target only the root LangSmith resolution first, moving from 0.16.2 to a tested meteorjson-based release such as [0.18.1](https://pypi.org/pypi/langsmith/0.18.1/json). The companion already resolves 0.18.0 with meteorjson 3.13.0 on CPython. [ChromaDB 1.5.9](https://pypi.org/pypi/chromadb/1.5.9/json) still requires `orjson>=3.9.12` in both environments. Require a reviewed upstream ChromaDB release removing that requirement or a verified fixed orjson release, then enforce safe minimum versions in published metadata where necessary. Replacing the backend or changing application imports would leave the transitive requirement unresolved.
2. If separately approved, trial [meteorjson](https://pypi.org/project/meteorjson/) with `meteorjson[orjson]==3.13.0` in non-published environment groups and [uv exclusions](https://docs.astral.sh/uv/reference/settings/#exclude-dependencies) via `exclude-dependencies = ["orjson"]` under `[tool.uv]` at **each** independent project root. Lock the extra's `meteorjson-orjson~=0.1.0` dependency. The [0.1.0 shim](https://pypi.org/project/meteorjson-orjson/) uses interpreter startup hooks to alias imports. PyPI records Trusted Publishing from Trail of Bits commit `bdfa9aea7d3fc5b83f776465f6f19f447631c641`. The inspected wheel matched SHA-256 `a6fb3a285d6a8388b5aaf9de3ff721acedcb3b195a98c9767f4ede9998e6db40`. It was not installed.
3. [Trail of Bits](https://blog.trailofbits.com/2026/12/10/unpatched-critical-vulnerabilities-in-orjson/) documents fixes and API compatibility with orjson 3.13. CPython 3.10–3.15 covers the engine's tested 3.11–3.13 matrix and Studio's 3.12. This is a temporary bridge with support ending 2027-05-31. Verify platform wheel attestations, startup hook behavior, `loads`, `dumps`, NumPy serialization and ChromaDB round trips before use.
4. The alias supplies no `orjson` distribution metadata. Exclusion leaves ChromaDB's requirement unsatisfied for `pip check`. Ordinary pip ignores uv policy and can install vulnerable orjson alongside the shim. A successful uv trial alone cannot close E004. Require unsuppressed audits of both environments, fresh wheel and sdist pip installs, dependency checks and full engine, browser and companion gates. Repeat G1 and G2 on **any** lock change before reviewing live permission. Neither lock nor dependency declarations were edited in this remediation.

### E005 · Hosted isolation pending execution

[Push 50786114994](https://github.com/ivnmoreno/docpipe-maestro/actions/runs/50786114994) and [PR 50786169969](https://github.com/ivnmoreno/docpipe-maestro/actions/runs/50786169969) used runner 2.338.2, provisioner 20261207.648, Ubuntu 26.04.1 LTS x64, image `ubuntu-26.04` version `20261214.36.1`. The push recorded CPython 3.12.16 and Chromium 161.0.8219.4. The original user namespace setup failed with `unshare: write failed /proc/self/uid_map: Operation not permitted`.

The Studio job now selects the [Ubuntu 26.04 hosted runner](https://docs.github.com/en/actions/reference/runners/github-hosted-runners) and uses [Docker network none](https://docs.docker.com/engine/network/drivers/none/) with runner binaries and no registry pull. The test process runs as the non-root runner UID with all capabilities dropped, no new privileges, a read-only checkout and writable test scratch and reports. The Docker socket stays outside. A distinct network namespace, sole loopback interface, route denial, traced negative control and positive listeners are mandatory. Failures abort without fallback. Local runs retain verified user and network namespaces.

Local shell and workflow parsing, same-namespace refusal, missing hosted configuration refusal and the full local test run were checked. The local Docker daemon is unavailable. A fresh hosted push and PR must verify the container, strace, both gates and Chromium and retain `runner.txt` and the Studio artifacts. T079 remains open.

### Protected baseline and exceptions

The original `reports/baseline.json` at revision `d0800358621cb37224c78ed6ddc3cfb7c163a3cb` is unchanged. An independent SHA-256 comparison matched 259 files exactly and the two pre-existing owner approvals below. Tags are unchanged. The authorized `scripts/verify.py scope` now verifies the original baseline digest, both original Git blobs and both replacement digests. The formatted Python AST including type comments is identical. The parsed TOML differs only in the approved sdist selection. The original integration manifest remains byte-identical. Eight negative controls rejected substituted hashes or Git blobs.

| Approved pre-existing change | Original SHA-256 | Approved SHA-256 |
| --- | --- | --- |
| Root `pyproject.toml` distribution file selection | `ed352e86b9df85099232029b3e4e3e2658e8a84b7ebfc069185dbb9b8316eaa7` | `4be45cb53ca022d42b84351c8d85ccc2f82712c9556a013f4e3406bd1f8c4f02` |
| `.specify/scripts/bash/markdown_sections.py` formatting | `b41b20010768e571ac007ecf6674be1df03f859a01e115ef8860dcf6932a4703` | `f0e05f7db9e92fabf84e6a0ccf1fd210237e256a4bb821bb23ab427b4dcb20c5` |

### Final local verification

- T083 passed in separate locked environments on CPython 3.11.17, 3.12.3 and 3.13.17. Each passed all four quality commands, seven API and purity tests, 16 reverse tests, 11 PII tests and all 290 engine tests. Overall coverage was 90.51% and branch coverage was 82.92% for each interpreter.
- T087 passed for the dirty-tree build `0.5.1.dev2+g9078592f5.d20261221`. The 63-member wheel and 113-member sdist contain zero Studio files. All required tracked payloads matched the checkout. Normalized requirements and extras, strict Twine, both clean installations, version, help and 36 public exports passed. See `archive-inspection.json` and `packaging.json`.
- Fourteen launch and transport regressions raised branch coverage from 164/202 to 179/202 (88.61%). All 94 tests including 13 Chromium cases passed. The transport production code and the 64-case native-traced matrix are unchanged. See `coverage-review.json`.
- The disposable LangSmith upgrade retained orjson via ChromaDB. All four bridge probes passed JSON, NumPy and ChromaDB checks but failed pip dependency validation. Pip would reinstall orjson 3.13.0. Both unsuppressed audits reported eight unique advisories. See `dependency-proposal.md` and `dependency-experiments.json` in the bundle.
- The checkout remains uncommitted. T079 and T086 still require clean hosted results, dependency remediation and the applicable cross-platform and PR checks. T088–T092 and T095 remain open. No real model was contacted. The control plane retains the acceptance decision.
