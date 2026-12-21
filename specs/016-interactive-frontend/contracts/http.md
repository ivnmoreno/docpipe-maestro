# Studio HTTP contract v1

[OpenAPI 3.1 schemas](openapi.yaml) specify closed JSON objects and result variants. These rules supplement schema validation, including byte limits, strict lexical types and cross-field invariants. [Data model](../data-model.md) defines projections. This interface belongs exclusively to the companion.

## Transport and validation order

1. Serve plain HTTP on the IPv4 loopback socket only. Construct the expected Host `127.0.0.1:<effective-port>` and Origin `http://127.0.0.1:<effective-port>` from the validated bind settings. The launch port must be 1024–65535 and distinct from Ollama port 11434. Check the actual loopback peer and exactly one matching Host on all requests, including static assets. Reject unexpected, duplicated or null Origin. Require exactly one matching Origin for every POST. Reject cross-site fetch metadata on API requests. Ignore forwarded authority, disable proxy headers, trailing slash redirects, CORS and automatic interactive docs. Same-origin browser fetch supplies Origin on POST. Non-browser callers must supply it explicitly. These checks do not authenticate local processes.
2. Allow only the routes and methods below plus GET of the fixed UI asset list. No parameters in URLs, GET bodies, form submissions, content encodings or uploads. Return 404 on unknown paths and 405 with Allow on wrong methods. Validate browser origin before exposing route details. Malformed HTTP rejected by the server before dispatch may have a generic transport error without a JSON body.
3. For POST require `application/json` optionally with UTF-8 charset. Cap the actual body at 16,384 bytes before parsing, including chunked input. An outer ASGI guard checks declared length and counts incoming bytes, aborts oversize reads immediately and never forwards partial bodies. Reject inconsistent lengths and duplicate security headers. Parse once as UTF-8, rejecting invalid Unicode, duplicate keys, trailing data, invalid JSON, nonfinite numbers and nonobjects. No type coercion. Apply strict closed models before the operation gate. Suppress default validation payloads.
4. Send JSON with `Cache-Control: no-store`, `X-Content-Type-Options: nosniff` and `Referrer-Policy: no-referrer`. Enforce on the site `default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'; object-src 'none'`. No inline handlers or eval. Do not mount the checkout, runtime, directory listings, arbitrary file paths or debug routes.
5. Every application response has `outcome`, `local_only: true`, and measured `elapsed_seconds`. Measure elapsed time at the application boundary with a monotonic clock. For completed searches include `retrieval_seconds` measured around retrieve alone. `generation.elapsed_seconds` is the returned engine value. Preserve nulls. Never include a vector, prompt, raw exception, credential or local path.

## Operations

| Method and path | Request | HTTP 200 result and behavior |
| --- | --- | --- |
| GET `/api/v1/health` | None | `health` with startup identity, revision and modes. No operation lock or model calls. |
| GET `/api/v1/preflight` | None | `preflight` with service, embedding, generation, collection_state and issues. An unavailable service is a valid observation. Return 200 with explicit problems even if an observation fails. |
| GET `/api/v1/collection` | None | `collection` with collection_state and verified status. No service dependency. Unsafe, incompatible and unreadable stores produce errors. |
| POST `/api/v1/setup` | Exactly `{}` following UI confirmation | `initialized` with actual ingest and refreshed status. A successful unchanged run uses the same shape. Failures never fabricate a summary. Refresh preflight and status after failure. |
| POST `/api/v1/retrieve` | RetrieveRequest | `retrieval_only` with evidence, possibly []. No completion. |
| POST `/api/v1/ask` | AskRequest | `generated_answer`, `empty_context_refusal` or `model_reported_not_found` with evidence and generation. See partial errors below. |

Preflight probes only `GET http://127.0.0.1:11434/api/tags` with no redirects, proxy, credentials or retries. Use a two-second total deadline, including body reads, and at most 1 MiB. Accept a successful object with a models array and valid names. Accept `nomic-embed-text` or `nomic-embed-text:latest` for embeddings and exactly `qwen3.5:4b` for generation, stripping only the configured `ollama/` prefix from the expected identifiers. Do not treat other tags or an appended `:latest` as aliases for the explicitly tagged generation model. Reject ambiguous, conflicting, remote or malformed entries for the selected models. Other tags do not establish availability. Timeout or connection failure means unavailable. A malformed inventory or redirect means invalid. Blocked configuration prevents any probe. Only a valid inventory permits present or missing. Otherwise both are unknown. Return safe issues with corrective actions. Never download or start a model.

For setup and query, recheck locality, ownership, collection state and embedding availability under the gate. A missing generation model must not disable setup, retrieval or Ask. Ask evaluates generation readiness **only after** successful nonempty retrieval. If a probe already returned both names, defer using the generation result until then. Results depend on actual calls, even if a probe succeeded.

## Query input

A minimal body is `{"question":"How many days of paid annual leave do full-time employees receive each calendar year?"}`. The following is a valid inspection request for retrieve only.

```json
{
  "question": "Can annual leave carry over?",
  "searcher": "default",
  "top_k": 3,
  "threshold": 0.4,
  "expand_parent": false,
  "follow_crossrefs": false
}
```

| Field | Accepted values | Omitted value |
| --- | --- | --- |
| question | String trimmed before validation and use, 1–2,000 Unicode code points | Required |
| searcher | `fts5_hybrid` or `default` | `fts5_hybrid` |
| top_k | JSON integer token 1–10. Reject true, 1.0, 1e0 and numeric strings | 5 |
| threshold | null or finite JSON number in [0,1], excluding booleans | null |
| expand_parent | Boolean. Ask requires true | true |
| follow_crossrefs | Boolean. Reject true when expand_parent is false | Effective expand_parent |

Reject every other field, including rerank, where, source paths, generation parameters, provider settings and client-supplied evidence. Never silently change an explicitly incompatible combination. Validate the strict token form before a schema validator can treat 1.0 as an integer.

## Decision table for Ask

| Retrieval and generation | HTTP | Outcome | Response invariant |
| --- | --- | --- | --- |
| Retrieval failed | Respective error | error | No evidence or generation claim |
| Zero results, public answer call returns exact refusal | 200 | empty_context_refusal | Empty evidence, real Refusal result, no readiness requirement for generation |
| Sections, model returns exact refusal text | 200 | model_reported_not_found | Nonempty parents and actual generation metadata |
| Sections, other valid generated text | 200 | generated_answer | Nonempty parents, actual result including truncation |
| Sections, confirmed service or generation model unavailable | 503 | generation_unavailable | Keep ordered evidence, generation null, error included |
| Sections, preparation or completion failed | 500, or 403 for policy/locality block | generation_failed | Keep ordered safe evidence, generation null, error included |

Use the returned text exactly after the engine's own stripping. Do not translate a policy block, empty response error, missing store or timeout into a refusal. A failure during the empty-context guard returns a normal error. Validate evidence before any generation. A timing or model field alone never proves a completion. No streaming, HTTP 200 partial failures or invented citations.

## Normalized errors

All failures carry `error: {code, message, action}` with short predefined text. Except for the two partial Ask shapes, use `outcome: "error"`. In preflight the same problem objects appear in `issues`. A pre-operation failure never includes a previous result. Use the most specific known cause, no exception-string matching.

| HTTP | Codes and conditions | User action |
| --- | --- | --- |
| 403 | `forbidden` for authority/origin, `locality_blocked` for destination or transport restrictions, `policy_blocked` for PiiBlockedError | Use the displayed local address or correct local policy settings outside Studio. Do not retry automatically. |
| 404 / 405 | `not_found` / `method_not_allowed` | Return to the application. |
| 409 | `busy`, `setup_required` for empty or partial query, `unsafe_store`, `model_mismatch` for incompatible status or ModelMismatchError, `sample_invalid` for failed inventory | Wait, confirm setup, or request local integrity review as appropriate. Never suggest deleting or resetting a store. |
| 413 / 415 / 422 | `too_large`, `unsupported_media`, `invalid_request` including malformed JSON, unknown options and unsupported combinations | Shorten or correct the submission. Do not echo invalid values. |
| 503 | `service_unavailable`, `embedding_missing`, `generation_missing`, `status_unavailable` for inaccessible status | Check the local service, prepare the required model or check permissions and refresh. Only the first and third can produce generation_unavailable. |
| 500 | `missing_extra` for MissingExtraError, `credential_error` for MissingCredentialError, `registry_error` for RegistryError, `unsupported_format` for UnsupportedFormatError | Verify the locked installation, fixed local configuration or bundled sample as applicable. Never request credentials in the UI. |
| 500 | `engine_error` for other DocpipeError, `internal_error` for unexpected or invalid results | Retry only after checking readiness. Report a persistent error using its code. |

The OpenAPI `Unavailable` and `Failed` schemas define the two partial responses. The browser decodes and validates recognized error bodies before branching on HTTP success. Unrecognized or missing responses produce a local communication error. Never inject server error pages into the UI.
