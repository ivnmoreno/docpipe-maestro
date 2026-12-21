# Browser interaction contract

[HTTP contract](http.md) · [Data lifecycle](../data-model.md) · [Acceptance walkthrough](../quickstart.md)

## Navigation and visual structure

Serve one semantic HTML5 shell at `/`. Dashboard is the default. Real links to `#dashboard` and `#query` support Back, Forward and direct entry. Unknown fragments return to Dashboard. Set the current link, document title and main heading on navigation. Move focus to the new heading and hide inactive content from the tab order. Put a skip link first. Never encode questions, evidence or settings in URLs.

Use a restrained light background, dark high-contrast type, a single accent for primary actions and consistent spacing. Use system fonts, tabular numbers for metrics and readable line lengths for evidence. The header carries the product name, live/local label and engine identity. Show text alongside every status icon. Keep locality and “PII policy off for public samples” distinct. Use only working controls. No decorative percentages, future workspaces, replay data or fabricated activity.

| Module in `examples/demo/site/` | Responsibility |
| --- | --- |
| `index.html`, `styles.css` | Landmarks, nav, labeled form, native confirmation dialog, status regions, responsive layout and focus styles |
| `main.js` | Boot, hash navigation, event binding and rendering from current state |
| `state.js` | Single in-memory state, transitions, request sequence and invalidation |
| `api.js` | Fixed same-origin routes, JSON with no credentials or redirects, response checks and sanitized transport errors |
| `dashboard.js` | Readiness, sample confirmation, setup result, source inspector and refresh |
| `query.js` | Draft, suggestion, search options, submit intent, help text and errors |
| `results.js` | Answer and evidence views, timing, metadata, exception markers and partial results |

## Dashboard

1. Show identity promptly. Fetch health independently, then sequence preflight and collection reads so the page never competes with itself for the gate. Reserve space for loading text. Do not initialize on load. Distinguish application unreachable, model service unavailable, model missing and unknown readiness.
2. Place the next action above the source list. Show per-model readiness and corrective guidance, collection name, locked model, dimension and three totals. Show verified zeros only. If unavailable, display “Status unavailable” with no stale metrics. A source disclosure exposes version, profile, byte size, indexing time and child and parent counts for each safe name.
3. **Initialize sample collection** opens a labeled confirmation listing the five filenames, POLICY, the separate local Studio store and unchanged-input behavior. Initially focus Cancel. Escape and Cancel close without a request and restore focus. Confirm posts exactly one empty object. Disable only actions unavailable in this state and explain why. While setup or query is running, prevent a second submission from either view. Keep the submitted snapshot immutable until the request resolves. Allow unchanged repeats and verified partial retries. A missing generation model never blocks setup.
4. Announce “Indexing sample documents” without invented progress. On success show indexed and skipped names, written counts and refreshed totals separately. Offer **Go to Query**. On error show the action, refresh safe status and preserve the failure message. A lost connection leaves completion unknown. Offer **Refresh status** without retrying setup.

## Query

Keep the question above the result area. On wide screens place options beside the question and answer, with generous full-text evidence below. On narrow screens stack in reading order with wrapping controls and metadata. Never hide the evidence behind the answer.

- A labeled textarea accepts free text. Choosing “How many days of paid annual leave do full-time employees receive each calendar year?” fills the draft without submitting. Count trimmed code points. Associate inline errors with inputs and focus the first invalid field.
- Present hybrid and default search, final result limit, optional child-score threshold, parent expansion and additional cross-document references. Start with the [request defaults](http.md). Explain that search may consider more candidates and scores are search rankings, never confidence. Turning off expansion clears and disables cross-references, labels results as fragment inspection and disables Ask with an explanation. Restore the prior cross-reference choice when parents return.
- Provide separate **Retrieve evidence** and **Generate answer** buttons. When setup or embedding is missing, show the next action and link to Dashboard. When generation is missing, explain the limitation and keep both actions available with parent expansion. An empty-context Ask still works.
- Announce the selected operation accurately. A buffered Ask can say “Retrieving evidence and preparing an answer”. Do not claim a particular internal phase or stream fabricated tokens.
- Show a separate answer area only for Ask. Distinguish generated text, empty-context refusal with no completion, model-reported absence with evidence, unavailable generation and failed generation. Preserve error guidance and evidence together for partial outcomes. Mark a truncated answer prominently. Show model, finish reason, elapsed generation time and all four token metrics. Missing values read “Unavailable”. A real zero remains zero.
- For both operations display total and retrieval timing. Evidence is an ordered list with source, section, clause and page when supplied, type, score, complete text and expandable technical metadata. Label ordinal numbers as context positions. Keep model citations plain text in M1. Never attach an inferred source or claim verification. Empty retrieval has its own message.

## State and recovery

| Event | Required transition |
| --- | --- |
| Launch or manual refresh | Load installation, service and collection state independently. Record availability and errors separately. Never let a stale successful response replace a newer failure. |
| Edit draft or options | Clear previously displayed answer, evidence and timings. Validate the new draft. |
| Submit | Snapshot draft and intent. Advance the request sequence, clear old results, set busy and disable duplicate actions. Navigation remains available. |
| Request resolves | Accept only the current sequence. Replace the result atomically, announce outcome, release local busy state and retain the draft. No automatic POST retries. |
| Competing request (409 busy) | Explain that another operation is running. Offer a manual readiness refresh. A disconnect does not cancel engine work. |
| Validation, security or engine error | Display known safe message and recovery action. Keep only the evidence supplied with this operation's partial error. Never reuse an earlier answer. |
| Reload, close or restored history page | Clear transient question and result state on a new session or restored page. Read current committed status. Disable form autocomplete and avoid persistent browser storage, service workers, analytics and chat history. |

## Safe rendering and accessibility checks

Use text nodes or `textContent` for all incoming strings, including metadata and model text. For case-insensitive, word-bounded matches of “except”, “unless”, “not entitled”, “subject to” and “provided that”, split the original text into text nodes and semantic mark elements with text children. Preserve whitespace, punctuation, casing and returned cross-reference notes. Assert the resulting evidence text equals the original. Never parse markup, construct links from answers or use data as selectors, event handlers or CSS.

Use visible keyboard focus, native controls, polite live status, urgent error alerts and busy semantics on changing regions. Keep focus stable through updates and return dialog focus correctly. Respect reduced motion. Target at least 4.5:1 body text contrast and 3:1 for focus and control boundaries. Exercise 320, 390, 768 and 1280 CSS pixel widths, 200% zoom, keyboard-only navigation, long source labels, long unbroken text and mobile touch. Require no clipped actions, page-level horizontal scrolling, inaccessible results or color-only cues.
