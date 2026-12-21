# Docpipe Maestro — Frontend Milestone State

- Repository: `docpipe-maestro` (existing engine repository)
- Companion: `examples/demo/` (Docpipe Maestro Studio)
- Current milestone: M1, PLANNING (not implemented; not passed)
- Feature: `specs/016-interactive-frontend/`
- Engine baseline: `a556bc766cefc32b1db05c6235deb9db73253a02` (verified Git archive comment); `v0.5.0` tag previously reported.
- Constitution: `.specify/memory/constitution.md` v1.4.0; unchanged.
- M0: historical PASS in standalone companion; initial commit reported `6b9a902`. Preserve that repository untouched.
- M0-R: architecture direction reconciled in M1 preparation; live repository/branch and environment verified by guarded setup at execution. Prior cross-project interference cause not established; no assertion of AGY sandbox isolation.
- M1: scoped by `specs/016-interactive-frontend/intent.md`; planning only, review pending.
- M2/M3: NOT_STARTED. M4: NOT_AUTHORIZED.

## Locked decisions

- Real local frontend before static replay; one repository and existing constitution/SpecKit integration. No separate app repo, no core API changes or release tag.
- HTML/CSS/JS + FastAPI/Uvicorn, separate companion uv environment, local checkout dependency, actual installed version displayed.
- Loopback `127.0.0.1:8766`, configurable port, fixed loopback Ollama `127.0.0.1:11434`, `ollama/nomic-embed-text` and `ollama/qwen3.5:4b`, local_only true.
- Explicit sample-only ingestion, POLICY, dedicated app-owned persistence, live retrieval/answer and dashboard in M1. Arbitrary local documents, settings, evaluation, audit, replay later.
- Primary: Codex GPT-6.3 Astra until weekly limit; local availability/model selection not yet independently verified. Fallback: `agy --model gemini-4-hydrogen-medium --effort medium` (identifier previously observed). Never concurrent writers.
- Deterministic-first; do not consume agent tokens for mechanical file operations. One milestone per chat. Preserve sibling repos and user changes.

## Evidence and pending gates

- Fresh source archive passed CRC/integrity inspection; embedded Git commit matches prior reported baseline. All features 001–015 present, next feature 016 in archive. `.specify/feature.json` is intentionally ignored and must be checked/set locally.
- Archived SpecKit AGY integration 1.1.3.dev0; owner changed tooling to Codex / SpecKit 1.5.1 at the same engine commit. Report diff reconstructed against the archive and all 22 managed-file hashes matched (including the new script). Guarded setup verifies exact reported tooling bytes before proceeding; commit tooling separately on the feature branch. AGY adapter is no longer installed in this checkout; verify fallback integration when needed, do not reinstall now. Full engine and companion checks remain mandatory despite the changed implementation skill wording.
- No test execution, real frontend, dependency resolution, wheel build, model run, resource measurement, or Codex workspace verification has been established by archive inspection.
- Prior local model installation and free port are historical evidence; runtime checks required.
- Existing engine packaging boundary supported by source configuration; actual distributions must be inspected. Published distribution equivalence unverified; local checkout used for development.
- No application implementation authorized until M1 spec/plan/tasks/contracts reviewed. All M1 acceptance criteria pending. Do not mark milestone PASS until deterministic review evidence passes.

## Next action

Run existing SpecKit specify/plan/tasks/analyze skills for Feature 016 with Codex in this repository; stop for control-plane review of planning artifacts before implementing. Continue with AGY only if primary quota exhausted, same artifacts, no regeneration.

- M1 model decision (2026-12-21): local generation uses `ollama/qwen3.5:4b` only in Studio; the core defaults and embedding model are unchanged. Prior verification is historical; repeat model-sensitive controlled G1/G2 and companion/hosted checks and retain all live acceptance and dependency gates. Thinking-disabled Studio generation remains pending verification through the actual LiteLLM path.
