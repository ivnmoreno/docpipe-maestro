# Feature Specification: Docpipe Maestro Studio — Working Local Frontend

**Feature Branch**: `016-interactive-frontend`

**Created**: 2026-12-20

**Status**: Draft for review · M1 acceptance pending

**Input**: [Feature 016 intent](intent.md), governed by the [constitution v1.4.0](../../.specify/memory/constitution.md), [milestone roadmap](../../MILESTONE_ROADMAP.md) and [milestone state](../../MILESTONE_STATE.md).

A local user can index five bundled documents, ask a question and check the answer against the exact passages the engine used. After launching Studio, the user completes the entire workflow in a browser without using the engine command line.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Check readiness before indexing (Priority: P1)

I want to know what is running on my machine, what data is available and what I need to do next.

**Why this priority**: A first visit must be useful even when local models are unavailable.

**Independent Test**: Launch from a prepared clean checkout with the model service stopped. Open Dashboard, then repeat with each model missing in turn and with both present.

**Acceptance Scenarios**:

1. **Given** a free default port and no running model service, **When** I launch Studio, **Then** Dashboard opens in live local mode, identifies the installed engine and configured models, shows the service problem and explains how to recover.
2. **Given** a responding service, **When** I check readiness, **Then** I can distinguish each model's availability, an empty collection, an incompatible collection and an unreadable status. Only a confirmed empty collection shows zero totals and first-use guidance.
3. **Given** an occupied port, **When** I launch Studio, **Then** it explains how to choose a valid alternative and leaves the existing process running.

---

### User Story 2 - Initialize and inspect the sample (Priority: P1)

I want to know exactly which documents Studio will index and where they will be kept before I agree.

**Why this priority**: A real, isolated collection makes the first search possible without putting personal files at risk.

**Independent Test**: With the embedding model available and an empty dedicated store, cancel setup, confirm it, repeat it and restart Studio. Compare the source list and counts at each step.

**Acceptance Scenarios**:

1. **Given** an empty collection, **When** I browse, attempt a query or cancel **Initialize sample collection**, **Then** no indexing takes place and Studio explains the setup required.
2. **Given** the five validated public samples, **When** I confirm the separate local destination, **Then** Studio indexes just those files and shows what it indexed or skipped, the counts written and refreshed collection details.
3. **Given** successful setup, **When** I repeat it without changes and restart, **Then** all five files are skipped, no duplicate content appears and committed source versions and totals persist.
4. **Given** a missing or altered sample, an unsafe path or an incompatible store, **When** I request setup, **Then** Studio refuses before writing to the collection, explains the problem safely and preserves existing data.

---

### User Story 3 - Find the rule and its exception (Priority: P1)

I want to search a policy and read the complete evidence so I can tell whether a rule applies to me.

**Why this priority**: Evidence is useful on its own and lets users check generated answers.

**Independent Test**: Use a prepared collection with only the embedding model available. Run the suggested leave question with both search methods and compare expanded sections with individual matches.

**Acceptance Scenarios**:

1. **Given** the indexed sample, **When** I select “How many days of paid annual leave do full-time employees receive each calendar year?” and choose **Retrieve evidence** with the initial settings, **Then** I can read Section 1, Clause 1.1 of `hr_leave_policy.md`, including both 20 days and the exclusion during the initial 90-day probationary period.
2. **Given** a typed question, **When** I adjust the search method, result limit, minimum score or expansion options, **Then** the search uses those choices and displays full results in engine order with source details and scores. No answer is generated.
3. **Given** I turn off parent expansion, **When** I inspect individual matches, **Then** Studio identifies them as fragments, turns off cross-references and prevents generation until I restore full sections.
4. **Given** a successful search with zero matches, **When** I view the results, **Then** I see an empty result distinct from a failed search or an uninitialized collection.

---

### User Story 4 - Check a live answer against its evidence (Priority: P1)

I want a grounded answer and enough information to tell whether the model answered, lacked evidence or encountered a problem.

**Why this priority**: An answer that omits an exception or disguises a failure can mislead a reader.

**Independent Test**: Ask the leave question against the prepared sample with both local models. Compare the live response with Clause 1.1. Separately exercise empty retrieval, model-reported absence, unavailable generation and failed generation.

**Acceptance Scenarios**:

1. **Given** full sections and both models, **When** I choose **Generate answer**, **Then** I see the completed response, its actual generation details and the ordered evidence used for this question together.
2. **Given** retrieval succeeds with no evidence, **When** I ask even with the generation model missing, **Then** Studio shows “Not found in the provided context.” as an empty-context refusal with zero completion calls.
3. **Given** nonempty evidence, **When** the model itself returns that exact refusal, **Then** Studio identifies a model-reported absence and keeps the evidence visible.
4. **Given** nonempty evidence, **When** generation is unavailable or fails, **Then** Studio identifies which occurred, retains the evidence and offers a recovery action. It never presents an earlier answer as current.
5. **Given** a truncated response or unavailable usage counts, **When** I inspect the result, **Then** I can see the truncation warning and distinguish missing counts from measured zeros.

---

### User Story 5 - Use Studio safely across interruptions (Priority: P2)

I want to navigate on a small screen or by keyboard and understand when it is safe to retry an operation.

**Why this priority**: Clear feedback prevents overlapping work and accidental repeats. These checks are mandatory for M1.

**Independent Test**: Navigate Dashboard and Query by keyboard at desktop and mobile widths. Disconnect during an operation, retry from a second tab and attempt a second launch against the same store.

**Acceptance Scenarios**:

1. **Given** either screen size, **When** I navigate without a pointer, **Then** I can reach every available action, see focus, read full evidence and perceive progress, errors and status changes without relying on color or motion.
2. **Given** work is running, **When** the browser disconnects and another request arrives, **Then** Studio reports busy until the operation finishes. It makes no claim that disconnecting cancelled the work.
3. **Given** an active instance, **When** another instance on a different port targets the same store, **Then** the second cannot use the store and the first remains usable.
4. **Given** completed queries, **When** I restart Studio, **Then** the collection is unchanged and no conversation history reappears.

### Edge Cases

- A service response alone cannot establish that either configured model is present. A timeout, an unrelated model tag and a missing model must never yield a false ready state.
- A failure partway through indexing must report failure and reflect real committed state. Preserve each source's last committed version without promising rollback of other successful source commits.
- A failed retrieval never counts as zero matches. An unrelated question may still retrieve evidence.
- Missing clause or page information stays absent. Ambiguous source references remain plain text. Markup in questions, filenames, documents or answers must stay inert.
- Reject blank or oversized questions, type substitutions, non-finite scores, conflicting options, unknown fields and attempts to select other files, models or destinations before engine work.

## Requirements *(mandatory)*

### Functional Requirements

#### Launch and readiness

- **FR-001**: Studio MUST launch on supported Linux from a prepared checkout with one documented command, without a browser build step or global path changes. It MUST bind only to `127.0.0.1:8766` by default, allow a validated port override only and fail safely on conflicts. Resource and data locations MUST be independent of the working directory.
- **FR-002**: Dashboard MUST identify live local operation, the installed engine version, available checkout revision and known local modifications. It MUST distinguish locked local-only operation from the absence of a policy for detecting or masking personally identifiable information (PII) in these public synthetic samples.
- **FR-003**: Studio MUST provide lightweight identity and bounded readiness checks without indexing, generating or downloading. It MUST check each configured model including applicable tags, report collection readiness independently and explain how to address missing prerequisites or embedding incompatibility.
- **FR-004**: Dashboard MUST show real collection and per-source details from engine status. Unavailable data MUST remain unknown. Studio MUST never invent metrics, progress percentages or call counts.

#### Explicit sample setup

- **FR-005**: Studio MUST start ingestion only after the user confirms **Initialize sample collection**. The confirmation MUST identify the public sample and separate local destination. The request MUST accept no setup parameters. Startup, status checks and queries MUST never ingest.
- **FR-006**: Studio MUST validate paths and reproducible content hashes for the complete set below before ingestion. It MUST stage exactly these tracked files together in one flat, app-owned directory, preserving bytes and filename source keys. No recursive discovery, symlinks or extra inputs are allowed.

| Tracked directory | Permitted filenames |
| --- | --- |
| `tests/fixtures/policy_corpus/` | `hr_leave_policy.md`, `travel_expenses_policy.md` |
| `tests/fixtures/eval_corpus/` | `information_security_policy.md`, `incident_response_runbook.md`, `procurement_vendor_policy.md` |

- **FR-007**: Setup MUST use incremental POLICY ingestion into `demo_policy` under `examples/demo/.demo-data/`. It MUST skip unchanged inputs, preserve committed data on failure and report actual ingestion results plus refreshed status. Destructive synchronization is excluded.
- **FR-008**: Studio MUST reject path escapes, incompatible or unexpected pre-existing contents and foreign collections without overwriting them. Runtime and temporary data MUST remain private to the companion and excluded from version control. Studio MUST leave the user's `.docpipe`, secrets, unrelated files and sibling repositories untouched.

#### Search and answer behavior

- **FR-009**: Query MUST offer typed questions, the suggested question in Story 3 and separate **Retrieve evidence** and **Generate answer** actions. Both MUST use the same validated retrieval choices directly, with reranking off.

| Choice | Initial value | Acceptance rule |
| --- | --- | --- |
| Question | Typed or suggested | Text of 1–2,000 characters after trimming |
| Search method | Hybrid (`fts5_hybrid`) | Hybrid or `default` only |
| Result limit | 5 | Integer from 1 through 10, excluding booleans |
| Minimum score | Unset | Unset (null) or a finite number from 0 through 1 inclusive |
| Expand matches to parent sections | On | Boolean, required on for generation |
| Follow cross-references | On with parent expansion | Boolean, disabled and off without parent expansion |

- **FR-010**: Studio MUST explain that the threshold applies to individual child matches before expansion, that the limit bounds final results even if more candidates are searched and that scores do not measure confidence. Child-only inspection MUST reject generation and incompatible cross-reference requests.
- **FR-011**: Retrieval alone MUST work without the generation model and make zero completion calls. Studio MUST preserve engine order, full text, source details, type, scores and returned `[Crossref ...]` text. It MUST emphasize exception markers such as “except”, “unless”, “not entitled”, “subject to” and “provided that” without altering the wording.
- **FR-012**: For an answer, Studio MUST retrieve afresh, use the public engine's role-separated grounding and detailed answer facilities with the question and ordered sections, and report actual context presence. It MUST show the buffered result with that evidence. Source numbers indicate context order only. Link model references only to unambiguous matches and never invent or certify citations.
- **FR-013**: With zero sections, Studio MUST use the engine's exact deterministic refusal after its locality and outbound checks, independent of generation readiness. Retrieval may already have used the embedding model. With sections, Studio MUST distinguish a generated answer, model-reported “Not found in the provided context.”, unavailable generation and failed generation. Both failures MUST preserve evidence and carry actionable errors.
- **FR-014**: Each operation result MUST identify its outcome, local-only setting and measured elapsed times. Studio MUST expose only the applicable details listed under Key Entities and the safe failure information in FR-020, preserve null values, flag truncation and exclude embedding vectors, private paths and unrelated engine data.

#### Interaction, isolation and recovery

- **FR-015**: Studio MUST provide Dashboard and Query navigation, collection inspection and distinct question, controls, evidence and answer areas. It MUST support mobile and desktop layouts, labels, keyboard navigation, visible focus, reduced motion and announced loading, busy, offline, empty, error and completion states. Omit controls for unavailable workspaces.
- **FR-016**: Studio MUST serialize engine work until each operation actually exits, reject concurrent work as busy and enforce exclusive use of the store across instances. Queries MUST leave the collection manifest and lexical search contents unchanged. Studio MUST persist no chat history.
- **FR-017**: All model operations MUST enforce local-only use of `ollama/nomic-embed-text` for embeddings and `ollama/qwen3.5:4b` for answers at `http://127.0.0.1:11434`. Reject unsafe inherited destinations before calls. Prevent redirects, proxy forwarding, automatic downloads, external assets, telemetry and other external traffic during prepared runtime.
- **FR-018**: Studio MUST accept only the bound host and port, reject unexpected origins and require same-origin browser changes. Accept only bounded JSON objects for submissions, enforce the body limit before parsing and reject unknown fields or invalid combinations. Browser input MUST never control storage, collections, providers, model options, arbitrary filters or URLs.
- **FR-019**: Studio MUST serve only controlled site assets, enforce a restrictive content security policy and render untrusted values as plain text. Exclude permissive cross-origin access, debug traces, interactive service documentation and direct access to repository or runtime files.
- **FR-020**: Studio MUST distinguish invalid input, forbidden access, busy or setup conflicts, model mismatch, unavailable services and engine failures. Use safe recovery guidance for supported engine errors, including missing dependencies, confirmed credential problems, registration errors, policy blocks and unsupported formats. Never echo submitted values in validation errors or expose raw exceptions, private paths, inputs or secrets in diagnostics or logs.

### Key Entities

- **Operation status** — Outcome, local-only setting, total elapsed time, retrieval duration after successful search and applicable readiness issues or errors. Each issue includes a predefined code, explanation and recovery action.
- **Local installation** — Studio identity, installed engine and available revision information, local-only and PII settings, service, individual model and collection readiness.
- **Sample collection** — Name, locked embedding model and dimension, totals for sources, child matches and parent sections. Each source carries a safe relative name, version, profile, byte size, indexing time and child and parent counts derived from committed identifiers.
- **Setup result** — Collection, embedding model, indexed and skipped source names, child and parent counts written in this run. Collection totals describe all committed data.
- **Question and evidence** — A question and its search settings produce ordered matches. Each carries its identifier, parent identifier when present, full text, score, type, source, document version, section, clause, page, chunk index and embedding model.
- **Answer outcome** — The evidence and outcome for one question, with returned text, model, finish reason, truncation status, prompt, completion, reasoning and total token counts and elapsed generation time when reported.

### Scope and dependencies

Studio is a consuming application under `examples/demo/` in this repository. It MUST use only the checked-out engine's public API. The [locked companion boundaries](intent.md#boundary-and-implementation-choices) and [local safeguards](intent.md#ux-and-local-security) apply. Keep its environment, dependency lock, assets, documentation and tests separate. Never substitute a different engine or import root test helpers into the application. A missing public capability requires a separate decision.

Preserve engine source, root tests, dependencies and lock, existing workflows, constitution, SpecKit integration and Features 001–015. No repository creation, release, tag or tooling migration is in scope. The [HTTP contract](contracts/http.md) and [browser contract](contracts/ui.md) specify the reviewed behavior.

M1 excludes arbitrary documents, uploads or file picking, settings, collection management beyond sample setup, sync, removal, reindexing, evaluation, audit pages, replay, hosting, remote inference, streaming, accounts, sessions and policy editing.

### Constitution Check

| Principle | How the specification preserves it |
| --- | --- |
| I. Scope discipline | All browser and server behavior belongs to the companion. The engine's public contract stays unchanged. |
| II. Two phases | Confirmed setup owns indexing. Search and answer operations read committed data only. |
| III. Library purity | Studio owns fixed settings and introduces no engine configuration readers or browser credentials. Credentials remain environment-only. |
| IV. Search small, return big | The engine matches children and returns deduplicated parent sections for answers. Individual matches are inspection-only. |
| V. Exception preservation | Full evidence retains exclusions. The leave example and both mandatory engine safety gates remain required. |
| VI. Provider agnosticism and local-first default | The companion fixes local models without changing engine provider support. Prepared runtime must work offline. |
| VII. Structured correctness | The engine owns POLICY chunking, clause boundaries, cross-references and result definitions. Studio preserves their meaning and order. |

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: From a prepared clean checkout, a user can open Dashboard with one launch command, identify the unavailable prerequisite in each missing-service and missing-model case and recover without automatic downloads or indexing.
- **SC-002**: One confirmation indexes exactly five sources. One unchanged repeat skips all five and writes zero new matches or sections. After restart, every committed source version and count agrees with the prior status.
- **SC-003**: Users can run both search methods and, with the suggested question and initial settings, locate the 20-day entitlement and 90-day exclusion together. A reviewer checks the actual live answer against Clause 1.1 for both facts and supported attribution. Any omission, misstatement or unsupported claim leaves AC-05 pending control-plane review. Keep the original result with the finding.
- **SC-004**: All six outcomes are distinguishable in review — retrieval alone, an answer, empty-context refusal, model-reported absence, unavailable generation and failed generation. Both generation failure cases retain all retrieved evidence. Retrieval alone and empty-context refusal each cause zero completions.
- **SC-005**: A keyboard user can complete setup, search, answer review and error recovery at both mobile and desktop widths without losing access to any action or relying on color alone.
- **SC-006**: Overlap, disconnect and restart checks yield at most one active engine operation and one store owner. Repeated queries change zero committed source or lexical records and leave no saved conversations.
- **SC-007**: With external networking blocked and local communication allowed, the prepared application completes setup, retrieval and generation. Safety tests find zero unintended external requests, unauthorized file changes, executed untrusted content or leaked test secrets.

### M1 acceptance evidence

All ten [mandatory intent gates](intent.md#acceptance-criteria-mandatory-m1-gates) remain pending. The following evidence is required for subsequent review.

| Gate | Required demonstration |
| --- | --- |
| AC-01 | Clean Linux checkout, correct isolated environment and locked local engine, documented launch, alternate port and safe conflict behavior. |
| AC-02 | Protected files unchanged, engine wheel and source distribution free of companion assets, code and dependencies, public contract and purity intact. All existing checks and full engine suite pass, including reverse and PII gates and at least 80% branch coverage. No release tag. |
| AC-03 | Dashboard and retrieval checks across stopped service, missing models, empty store and model mismatch. |
| AC-04 | Verified five-file setup, repeat, failure preservation, actual status and restart comparison. |
| AC-05 | Live retrieval and answer capture, fidelity review of the leave rule and exception, both searchers, control mapping, child inspection and absence of vectors. |
| AC-06 | Disclose how zero evidence was obtained and observe zero completions with a call spy. Check model-reported absence, partial failures, missing counts and truncation separately. |
| AC-07 | Competing requests and instances, disconnect behavior, write boundaries and unchanged manifest and lexical contents. |
| AC-08 | Validation, hostile text, symlink, host, origin, content type, size and secret-canary checks. Record actual network-blocked local operation, external traffic observations and verification limits separately from dependency preparation. |
| AC-09 | Companion formatting, lint, security, strict typing and full tests pass with at least 80% branch coverage. Browser checks cover setup, search, answers, errors, keyboard and responsive layouts. Use companion-owned deterministic doubles for repeatable checks alongside real engine integration and live local evidence. Doubles must never supply runtime results. |
| AC-10 | Companion README covers prerequisites, launch, setup, tested workflow, limitations, security and privacy. Avoid unsupported privacy, isolation or compliance claims. Include a real screenshot if available and verification evidence in `review_bundle.zip`. Only the control plane may mark M1 passed. |

## Assumptions

- The first supported environment is a local Linux workstation. Dependency preparation and provision of the local service and models are explicit prerequisites for the full workflow. Dashboard remains usable without the service.
- The submission limit is 16 KiB before parsing. The [HTTP rules](contracts/http.md#transport-and-validation-order) apply to declared and streamed input.
- A controlled empty retrieval is acceptable for the refusal check if disclosed. Generated wording may vary. Review the captured live response for omissions or unsupported claims and record discrepancies without replacing it with a scripted answer.
- Mechanical preparation and verification use deterministic local scripts with one writer at a time. This specification authorizes no implementation or milestone advancement.
