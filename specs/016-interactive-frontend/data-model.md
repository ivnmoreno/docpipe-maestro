# Phase 1 data model — Studio

[Plan](plan.md) · [Wire schemas](contracts/openapi.yaml) · [HTTP semantics](contracts/http.md) · [Browser states](contracts/ui.md)

## Ownership and cardinality

One instance serves one local installation. One private store holds one collection, `demo_policy`. A successful setup commits exactly five sources. Each committed source owns child and parent identifiers. Many matches can share one parent. A query returns zero to ten ordered results and at most one buffered generation result. One tab retains a draft and only the latest operation in memory. There is no conversation, user or session record.

The engine's [shared types](../../src/docpipe_maestro/types.py) remain authoritative. Project explicitly into closed response objects. Never recursively serialize an engine instance. Keep the original ordered objects for generation and a separate safe view for the browser.

## Installation and readiness

The following field names are exact. `Envelope` and `Timing` describe shared response fields at the top level, without wrapper objects. `Health`, `Preflight` and `Problem` use the [wire names](contracts/openapi.yaml). Every listed field is required in its applicable shape unless marked optional. Nullable values remain present.

| Fields | Constraints |
| --- | --- |
| `Health.app`, `Health.engine_version` | Docpipe Maestro Studio and the actual nonempty installed engine version, resolved before readiness checks. |
| `Health.revision`, `Health.dirty` | Checkout revision string and Boolean change indicator, each null when unknown. |
| `Health.embed_model`, `Health.generation_model` | Fixed to `ollama/nomic-embed-text` and `ollama/qwen3.5:4b`, respectively. |
| `Health.pii_policy_enabled` | False for the public sample. Independent of local-only operation. |
| `Envelope.local_only`, `Envelope.outcome` | True and the route-specific outcome literal in [OpenAPI](contracts/openapi.yaml), including failures. This describes policy, not evidence of network isolation. |
| `Preflight.service` | One bounded probe yields `reachable`, `unavailable`, `invalid` or `blocked` per [inventory rules](contracts/http.md#operations). |
| `Preflight.embedding`, `Preflight.generation` | Each is `present`, `missing` or `unknown`. Both must be unknown without a valid inventory. No raw service response. |
| `Preflight.collection_state` | Independently report `empty`, `partial`, `ready`, `model_mismatch`, `unsafe` or `unavailable`. Only ready permits queries. The collection endpoint returns the first three as successful states and errors for the others. Busy is a transient error. |
| `Preflight.issues` | Array of safe Problem objects, empty when all checks succeed. Include each unavailable or blocked prerequisite. |
| `Problem.code`, `Problem.message`, `Problem.action` | Use a code from [normalized errors](contracts/http.md#normalized-errors) and nonempty predefined explanation and recovery text. No raw exception or input. |
| `Timing.elapsed_seconds`, `Timing.retrieval_seconds` | Finite nonnegative monotonic durations. Total time on every operation. Retrieval time only after a successful search, including empty results and partial Ask failures. Generation time belongs to the engine result. |

## Canonical input inventory

These SHA-256 values were computed from the five tracked files in the planning checkout. During implementation place this allowlist inside the companion, independent of the files being checked. Match exact relative source paths and compare against tracked bytes during review. A change to this inventory requires explicit review.

| Path under `tests/fixtures/` | SHA-256 |
| --- | --- |
| `policy_corpus/hr_leave_policy.md` | `cb91f7722953e1262c0d050bd2964154fdf6dcd42732d21fa979d7139edef351` |
| `policy_corpus/travel_expenses_policy.md` | `1069bf4dc22a167018cee0e1606bf8ae6445bbd580749d723b8bf65a13a95b31` |
| `eval_corpus/information_security_policy.md` | `c72bba7708bea7590d5f974e8d5e7f300683888ccad02d3018aab647a97e0a09` |
| `eval_corpus/incident_response_runbook.md` | `1d6881755269e24a46c67074b195905b5eab173ea0b483d8d9cddb718da9a82c` |
| `eval_corpus/procurement_vendor_policy.md` | `7c9e5894417b7aa91e80ca8ef48670a4f5f38a7e4181d01bc42ae8b567833711` |

Open only these regular files, traversing from trusted directories with no-follow checks on every component. Verify the opened file and bytes, reject links, and copy bytes unchanged to a fresh private flat stage. Check exact basename set, count, regular-file status and hashes again before calling ingest. Never include the inventory itself. Preserve source mtimes where possible. Reject same-size altered files even when their timestamp matches.

## Persistence and state transitions

All paths here are relative to `examples/demo/.demo-data/`. Use owner-only directories (0700), private files (0600) and restrictive umask on Linux. Check ownership, modes, containment and links before use. Reject nonregular files, foreign entries, unsafe permissions and multiply linked files. Trust the local OS account and checkout. This does not protect against a malicious process with the same account.

| Area | Authority | Lifecycle |
| --- | --- | --- |
| `instance.lock` | Studio | Stable no-follow lock file, nonblocking exclusive lock retained until process exit. Never unlink a live lock. |
| `owner.json` | Studio | Versioned ownership receipt for this store. Collection, expected fixture inventory version, phase, permitted relative file inventory and integrity digests for committed assets. No request text or credentials. Create exclusively on first initialization of an empty private runtime area, update atomically under exclusive ownership. |
| `work/`, `stage-*/` | Studio | Private clean working directory and temporary setup input. Keep separate from persistence. Only remove the temporary files created by the current operation after it exits. |
| `store/` | Engine | Always pass this absolute location. The collection manifest, lexical database and embedded vector store are engine-owned. No Studio database, edits, repairs, migrations or cross-project paths. |

### Ownership receipt

The internal receipt is created by Studio and is never part of a browser response. Its required fields have the following meanings.

| Fields | Constraints |
| --- | --- |
| `Owner.version`, `Owner.collection` | Recognized receipt format version and exact `demo_policy` name. Reject unknown versions and collections. |
| `Owner.inventory_version` | Reproducible identifier of the [reviewed five-file inventory](#canonical-input-inventory), independent of the current file contents. |
| `Owner.phase` | One of `empty`, `initializing`, `partial` or `ready`. Only a verified setup transition can change it. Never infer ownership from a directory listing. |
| `Owner.files`, `Owner.digests` | Permitted relative store paths and integrity digests for committed assets established under exclusive ownership. Initially empty. Apply only the G2-verified backend rules below. |

### Store transitions

Acquire the instance lock before starting the server or inspecting the store. An absent or empty private runtime root can be reserved without ingesting. Never adopt an unmarked nonempty area. Serialize first use including marker creation. On subsequent starts verify the receipt, directory inventory and integrity against the last trusted state before allowing the engine to open the store. Allow only the locked backend's documented and tested artifacts. Treat an unexpected collection, changed backing data or an unverifiable snapshot as unsafe. Fail closed on a crash during setup if ownership or completeness cannot be established. Capture the initial inventory from an exclusively created store, never by trusting arbitrary files at restart.

| Prior state and event | Next state and permitted action |
| --- | --- |
| New owned destination, public status returns zero sources and both totals zero, no backing data | Empty. Offer setup. No fabricated zero on read failure. |
| Confirmed setup and validated inventory, compatible destination and available embedding model | Mark setup in progress before engine writes. Hold the operation gate through final status, receipt update and cleanup. |
| Successful ingestion and matching status | Ready only with the five expected filenames, POLICY, expected hashes and versions, matching embedding model, positive dimension and committed child and parent counts per source, expected backing files and valid ownership. |
| Previously ready, unchanged repeat | Call the same incremental ingest. Expect five skips and zero new children and parents. Reconcile actual status, preserving committed versions. |
| Setup returns an error | Keep the failed operation distinct from the state of committed data. Recheck under the lock. A verified empty destination stays empty. A verified one-to-four-source subset becomes partial and permits explicit retry. A complete valid set may remain ready. If effects cannot be verified, deny access pending review. Never clear or roll back commits. |
| Restart with an initializing receipt or abandoned stage | Block access as unsafe pending review. Never finalize a receipt, delete an unknown stage or retry by inference. |
| Incompatible embedding identifier | Model mismatch. Refuse setup and queries. No automatic reindex. |
| Unreadable state or unexpected files, invalid receipt, unexpected source, profile, version or missing required backend | Unavailable for read failures, unsafe for integrity or ownership failures. Suppress untrusted data and block writes and queries pending review. |
| Ready, query or restart | No indexing. Recheck status and integrity. Source versions, identifiers, counts, manifest and lexical contents must remain unchanged. No receipt writes by queries. |

**G2 evidence.** Characterize the resolved backend on disposable fixtures before selecting any file-integrity rule. Compare quiescent snapshots of idle open/close, status, both searches, Ask and restart against a separate setup baseline. Require identical authoritative manifest, lexical records, source versions, child and parent IDs and logical collection data. Capture file digests as supporting evidence. Only reproducible housekeeping demonstrated by idle controls with intact logical data can be classified as maintenance. Never exempt a whole database from verification. Unexplained changes, missing proof or inability to enforce ownership block real store use. Keep read-only snapshot inspection in the verification harness. Runtime uses public engine operations and verified file checks only. Status alone cannot certify vector health or prove a store is empty.

## Engine results and projections

| Engine type | Safe projection and invariants |
| --- | --- |
| `CollectionStatus` | `collection`, nullable `embed_model` and `embed_dim`, `total_sources`, `total_children`, `total_parents`, sorted `sources`. Cross-check totals against records. |
| `SourceRecord` | `source` is a canonical basename. Pass `doc_version`, `profile` (POLICY), `size` in bytes and `ingested_at` in UTC. Validate `content_hash` against the prefixed inventory digest, version against its first 12 hex digits and `embed_model` against the collection. Use `chunk_ids` and `parent_ids` to validate identity and compute counts. Exclude these arrays, the hash, per-source model and `mtime` from the response. |
| `IngestResult` | `collection`, `embed_model`, `ingested`, `skipped`, `chunks_written`, `parents_written`. On success the two disjoint filename lists cover the five samples. Counts describe the call, separate from status totals. |
| `RetrievedChunk` | Inherits `id`, `text`, `parent_id`, `metadata` and `vector`. Omit vector even when empty. Include finite `score`. Preserve engine order and text. Parent has null parent ID. Child references its parent. |
| `ChunkMetadata` | Copy only `type`, `source`, `doc_version`, `section`, `clause`, `page`, `chunk_index`, `embed_model`. Check source and version against active records. Index starts at zero. Page starts at one when supplied. Clause and page may be null even when the text contains clause labels. |
| `GenerationResult` | Copy `text`, `model`, nullable `finish_reason`, `truncated`, nullable `prompt_tokens`, `completion_tokens`, `reasoning_tokens`, `total_tokens` and `elapsed_seconds`. Do not replace missing counts with zero, recompute totals or infer success from the existence of text. |

The [Source response](contracts/openapi.yaml) adds two derived fields. `Source.children` and `Source.parents` are the nonnegative lengths of the corresponding child and parent ID lists. Neither is an engine attribute.

## Question lifecycle

The [HTTP input rules](contracts/http.md#query-input) and [request schemas](contracts/openapi.yaml) apply before any engine work. Both requests are closed JSON objects. Only the question is required. All omitted options have the following defaults.

| Fields | Constraints |
| --- | --- |
| `RetrieveRequest.question`, `AskRequest.question` | String, 1–2,000 Unicode code points after trimming. |
| `RetrieveRequest.searcher`, `AskRequest.searcher` | `fts5_hybrid` by default, or `default`. |
| `RetrieveRequest.top_k`, `AskRequest.top_k` | Integer token from 1 through 10, default 5. Reject booleans, decimal or exponential forms and strings. |
| `RetrieveRequest.threshold`, `AskRequest.threshold` | Null by default or a finite number in [0,1], excluding booleans. |
| `RetrieveRequest.expand_parent`, `AskRequest.expand_parent` | Boolean, default true. Only Retrieve permits false. |
| `RetrieveRequest.follow_crossrefs`, `AskRequest.follow_crossrefs` | Boolean, defaults to effective parent expansion. Reject explicit true with expansion off. |

A failed retrieval makes no evidence claim. A successful retrieval returns an ordered list, possibly empty. Retrieve ends there. Ask passes the exact ordered sections through the public message builder. An empty list takes the deterministic branch. Nonempty evidence leads to a generated answer, model-reported absence or a partial error with evidence. Discard prompts and questions after use. Browser edits invalidate prior results. No records are written to logs, URLs, browser storage or a chat database.
