# M1 validation guide — Studio

**Future validation procedure.** These commands target the approved and implemented companion. The planning checkout contains no application, companion lock or test suite. No results below are claimed. Use a clean full-history CI checkout with tags or the designated project checkout. Do not initialize another repository or access siblings. Keep all smoke data disposable and app-owned. Never use an existing personal data directory.

[Plan and traceability](plan.md) · [Expected data](data-model.md) · [HTTP outcomes](contracts/http.md) · [UI expectations](contracts/ui.md)

## 1. Prepare dependencies separately from runtime

Use Linux with CPython 3.12, uv, Git, a supported Chromium installation for Playwright and local Ollama. For the live phase only, provide a prepared Ollama service at `127.0.0.1:11434` with cloud features disabled and the local models `nomic-embed-text` and `qwen3.5:4b` already provisioned. Do not connect to it during dependency preparation or isolated feasibility checks. For a dedicated acceptance service, set `OLLAMA_NO_CLOUD=1` on the **Ollama server** before startup and verify the service reports cloud access disabled, following the [Ollama local FAQ](https://docs.ollama.com/faq#how-do-i-disable-ollamas-cloud-features). Setting this only in Studio cannot change an already running service. Do not pull models from Studio. Dependency and browser installation may require network access during preparation only.

From the repository root in an isolated shell, check the feature branch or reviewed CI revision, preserve the initial status and confirm the protected baseline. Do not print environment values or open local secrets.

```bash
git branch --show-current
git rev-parse HEAD
git status --short
unset UV_PROJECT_ENVIRONMENT PYTHONPATH VIRTUAL_ENV
uv lock --project examples/demo --check
uv sync --project examples/demo --locked --python 3.12 --group dev
uv run --project examples/demo --locked python -m playwright install chromium
uv run --project examples/demo --locked python -I -c 'import sys, importlib.metadata as m, importlib.util as u; print(sys.prefix, m.version("docpipe-maestro"), u.find_spec("docpipe_maestro").origin)'
```

The interpreter prefix must be `examples/demo/.venv` and the import must point to this checkout's `src/docpipe_maestro/`. Compare installed distribution and displayed engine version. Verify the VCS revision and dirty state independently. Only the implementation author creates the initial companion lock with `uv lock --project examples/demo`. Repeat the locked checks on a fresh checkout after commit. Never regenerate a failing lock during acceptance.

## 2. Run deterministic companion gates first

From root, execute in the independent project. The proposed companion suite includes unit, contract, real-engine integration with controlled providers and browser tests in its default collection. Use disposable storage, synthetic canaries and a controlled service on isolated loopback. Never replace a live user's listener.

### Feasibility decisions

Before executing any probes, verify external traffic is denied and loopback is available in the isolated test environment. Keep real Ollama outside that environment. After dependency preparation, execute the two checks below separately in order from the repository root. Record exit status and evidence even on failure. T005–T012 use standalone harnesses. Recheck under the committed lock at T079. Do not let a successful retry erase a prior failure.

```bash
(
  cd examples/demo || exit 1
  mkdir -p reports || exit 1
  uv run --offline --no-sync pytest -v tests/integration/test_transport.py
)
```

**G1 transport.** Use the actual installed versions and supported controls. For each of cold direct embedding, the controlled legacy 404 fallback, generation and post-generation embedding, prove the intended path was exercised with successful controls. Then test 301, 302, 303, 307 and 308 redirects to another path on the same origin, another loopback port and an externally addressed sentinel inside the denied network. Require zero followed hops, unauthorized attempts including DNS, proxy traffic, telemetry, downloads and leaked canaries. Test unsafe inherited endpoints before any request. Preserve `reports/transport.json` with the lock digest, versions and observations. If enforcement is unsupported or unproven, block live model operations and report the exact failing path. Never patch a dependency or route around the engine.

```bash
(
  cd examples/demo || exit 1
  uv run --offline --no-sync pytest -v tests/integration/test_store_lifecycle.py
)
```

**G2 persistence.** Even after a blocked G1 assessment, run this check with disposable storage, synthetic data and controlled services under the verified isolation boundary. Save `reports/persistence.json` covering the [G2 observations](data-model.md#store-transitions). Compare idle controls with real engine reads before deciding which backend maintenance is safe. Uncertain ownership, unverifiable state or logical changes block real store use. Keep independent UI and deterministic checks available with denied operations. Neither a missing result nor a mock-only result passes a gate.

### Companion quality and browser evidence

```bash
(
  set -e
  cd examples/demo
  mkdir -p reports
  uv run --no-sync ruff format --check .
  uv run --no-sync ruff check .
  uv run --no-sync ruff check --select S src scripts
  uv run --no-sync mypy --strict src scripts tests
  uv run --no-sync pytest -v --junitxml=reports/companion-tests.xml --cov=docpipe_maestro_demo --cov-branch --cov-fail-under=80 --cov-report=term-missing --cov-report=json:reports/companion-coverage.json
  uv run --no-sync python -c 'import json; t=json.load(open("reports/companion-coverage.json"))["totals"]; assert t["num_branches"] > 0 and 5*t["covered_branches"] >= 4*t["num_branches"]'
)
```

T081 runs the complete suite once. For T082 audit the JUnit cases in `examples/demo/reports/companion-tests.xml` and Chromium execution evidence. Require all five browser files, all specified journeys and real engine integration to execute with zero failures or skipped required cases. Use focused reruns only for diagnosis. Validate the OpenAPI document and compare actual requests, statuses, error bodies and success responses against it. Include the stricter HTTP rules that schemas cannot express. The proposed `.github/workflows/demo-ci.yml` runs these isolated checks, with companion-owned doubles and no need for external models or root test helpers.

## 3. Preserve all engine checks

Run the existing [CI workflow](../../.github/workflows/ci.yml) unchanged. On clean runners repeat this root sequence with `PYTHON` set to 3.11 (at least 3.11.5), 3.12 and 3.13. Preserve separate coverage evidence per runner.

```bash
set -e
export LITELLM_LOCAL_MODEL_COST_MAP=true
uv lock --check
uv sync --locked --python "${PYTHON:-3.12}" --all-extras --group dev
uv run --no-sync ruff format --check .
uv run --no-sync ruff check .
uv run --no-sync ruff check --select S src/
uv run --no-sync mypy src tests
uv run --no-sync pytest -v tests/test_api_stability.py tests/test_library_purity.py
uv run --no-sync pytest -m reverse -v
uv run --no-sync pytest -m pii -v
uv run --no-sync pytest -v --cov --cov-report=term-missing --cov-report=json:coverage.json
uv run --no-sync python -c 'import json; t=json.load(open("coverage.json"))["totals"]; assert t["num_branches"] > 0 and 5*t["covered_branches"] >= 4*t["num_branches"]'
```

Root coverage configuration enables branches and requires an overall 80%. The extra check requires at least 80% of branches independently in each project. Preserve the full suite without exclusions. Require both named safety gates to collect and pass. Also require the existing minimal-core and missing-extra checks, macOS and Windows smoke, PR commit checks where applicable, dependency audit and [offline EvalForge workflow](../../.github/workflows/evalforge.yml). No live evaluation feature or release job is authorized.

On a clean 3.12 packaging runner with root development tools installed and a fresh output directory, run the existing packaging job including the following checks.

```bash
uv build
uv run --no-sync twine check --strict dist/*
uv run --no-sync python -m zipfile -l dist/*.whl
tar -tzf dist/*.tar.gz
git diff --exit-code a556bc766cefc32b1db05c6235deb9db73253a02 -- src/docpipe_maestro tests pyproject.toml uv.lock .specify/memory/constitution.md .github/workflows/ci.yml .github/workflows/evalforge.yml .github/workflows/release.yml
```

Inspect wheel METADATA and sdist PKG-INFO and compare normalized direct requirements and extras with the original project declarations. Inspect archive members for any companion code, assets or data. Check isolated installs of both distributions, CLI identity/help, 36 public exports and installed versions as in CI. Compare SpecKit and specs 001–015 to the reviewed tooling checkout `d0800358621cb37224c78ed6ddc3cfb7c163a3cb`, including untracked-file review. No release, tag or protected-file changes.

## 4. Launch and check readiness

Run from root without global import paths. Use controlled services only for the T079 launch checks. For T088–T091, **before launching the live workflow**, require passing G1 and G2 rechecks on the active lock, a prepared cloud-disabled service, and verified external-network denial for Studio, browser and Ollama with loopback allowed. Record independent evidence of the block and monitor DNS, connections, file access and downloads through the final restart. Neither UV_OFFLINE nor browser offline mode proves isolation. Without these prerequisites stop the live run and record the block.

```bash
export UV_OFFLINE=1
uv run --project examples/demo --locked python -m docpipe_maestro_demo
```

Open [Studio on loopback](http://127.0.0.1:8766/). In a controlled run with the model service absent, verify that Dashboard still opens and gives recovery guidance. Retest with service available and either model missing, a mismatched model lock, missing status and unreadable status. Confirm no automatic ingestion, downloads or fabricated counts. Use isolated test states without uninstalling models or stopping existing services.

With a deliberate test listener occupying the default port and no active Studio owner, verify a safe failure and unchanged listener. Exercise `--port 8877` appended to the launch command and confirm the matching origin. Reject invalid ports, a collision with the fixed model port 11434 and host overrides. Test launch from the companion directory with `uv run --locked python -m docpipe_maestro_demo`. Confirm identical data and asset locations. A second simultaneous instance on a different port must refuse the shared store.

Use these read-only checks from another terminal at the default port.

```bash
base=http://127.0.0.1:8766
curl --noproxy '*' -fsS "$base/api/v1/health"
curl --noproxy '*' -fsS "$base/api/v1/preflight"
curl --noproxy '*' -fsS "$base/api/v1/collection"
```

## 5. Exercise the real browser and local models

Complete T088 in §4 first. Keep the network block active throughout §§5–6 and the final integrity comparison. Use the actual local models. Include a distinct run with a prepared embedding-only service to demonstrate successful retrieval without generation. Preserve existing user models.

1. On a fresh owned store, visit both pages, attempt a query and cancel setup. Confirm no ingestion. Confirm **Initialize sample collection** once. Check the [five basenames, hashes and versions](data-model.md), POLICY, actual source and write counts and refreshed status. Repeat unchanged. Expect five skips and zero new child or parent writes. Restart and compare versions and counts.
2. With no operation running, capture the [G2 logical snapshot](data-model.md#store-transitions) including source versions, IDs, lexical and collection records. Supplement it with these file checks from root. Compare again after the query sequence and after restart, without repeating setup in between.

```bash
store=examples/demo/.demo-data/store
sha256sum "$store/manifests/demo_policy.json" "$store/lexical/demo_policy.db"
```

3. In Query select “How many days of paid annual leave do full-time employees receive each calendar year?” Retrieve with defaults. Locate `hr_leave_policy.md`, Section 1 Clause 1.1. Confirm 20 days and the initial 90-day probationary exclusion together. Exercise both searchers, limits, threshold endpoints, fragment inspection, cross-reference toggle and restored parents. Verify ordered text and metadata against engine results and no vector exposure.
4. Generate the answer with both local models. Record actual evidence and response for this public question, elapsed times, usage and finish details. Review whether the answer preserves both facts, accurately identifies the source and avoids unsupported claims. Record discrepancies for review. Do not substitute text. Retrieve again after generation to exercise the warmed provider path.
5. Check browser journeys at 320, 390, 768 and 1280 CSS pixels, keyboard only, 200% zoom and reduced motion. Verify dialog cancel/focus return, loading announcements, visible focus, contrast, status without color, wrapped evidence and accessible retries. Test two tabs, real disconnect during work, safe busy response until underlying return, stale-result removal and no restored chat on restart.

### Live answer review

For T092 keep the original live response and its evidence. Record whether it preserves both facts in Clause 1.1 and whether the attribution is supported. A missing or incorrect fact, unsupported attribution or unsupported additional claim leaves AC-05 pending control-plane review. Never replace the output or select only successful runs.

## 6. Prove refusal and recovery separately

Use the initialized healthy hybrid collection. Verify the real retrieval returns an empty list first. This query has no alphanumeric characters, which the inspected hybrid searcher handles deterministically. Keep the generation model missing in a separate controlled case while the embedding model remains available.

```bash
base=http://127.0.0.1:8766
for action in retrieve ask
do
  curl --noproxy '*' -fsS -H "Origin: $base" -H 'Content-Type: application/json' \
    --data '{"question":"???","searcher":"fts5_hybrid"}' "$base/api/v1/$action"
done
```

Expect `retrieval_only` then `empty_context_refusal`, both with empty evidence. The exact refusal is “Not found in the provided context.” Require null finish reason and token counts, false truncation and 0.0 generation seconds. Total time may include retrieval. HTTP output alone cannot establish call counts.

In a separate isolated integration process use a test-only call observer for `litellm.completion` without replacing provider functions. Keep public message building and detailed generation real. Assert zero calls for retrieval alone and empty Ask, including a disclosed controlled empty retrieval. Use a positive control with actual nonempty sections and a test-only completion returning the same refusal, assert one call, `model_reported_not_found` and retained evidence. Verify guards still execute before empty refusal. Isolate the spy from the cold-start transport test because importing LiteLLM can change the embedding route. Separately test missing generation, completion exception, null versus zero usage, truncation and failed retrieval against the [decision table](contracts/http.md). Never treat off-topic wording as proof of emptiness.

## 7. Safety, offline verification and review evidence

- Use disposable companion-owned test roots for changed hashes with unchanged size and time, missing files, untrusted symlinks, marker and store conflicts, partial commits and mid-operation errors. Verify no writes outside owned paths. Exercise two real processes and overlapping calls. Compare manifest and lexical digests and logical source counts and IDs. Investigate backend maintenance separately.
- Exercise unexpected Host and Origin, missing POST Origin, forwarded headers, non-JSON, malformed and duplicate keys, 16,384 versus 16,385 bytes including chunked input, unsupported controls, numeric edge cases and hidden static paths. Test untrusted HTML-like source, document, question, error and model values in a browser. Verify literal rendering, no active markup and no script execution. Inspect sanitized responses and captured logs for synthetic secret and path canaries. Trace file access using a disposable synthetic checkout environment, never actual personal data.
- Close T091 only after comparing the §5 snapshots after the query sequence and again after restart without re-ingestion. Verify that §4 isolation held throughout launch, setup, retrieve, ask, warmed retrieve and restart. Require successful real operations, no unintended external attempts and no unauthorized file access. Save the observation limits, CPU/GPU availability and peak memory in `examples/demo/reports/offline.json`. Missing proof leaves the gate pending.
- Assemble `examples/demo/reports/review_bundle.zip` by deterministic allowlist with a per-gate index, revisions, installed versions, lock and fixture hashes, commands and exit codes, test counts, separate coverage summaries, packaging inspection, browser evidence, actual public-sample answer and fidelity review, refusal mechanism and spy counts, offline proof, limitations and a real UI screenshot if available. Exclude secrets, environment dumps, runtime files, private paths, raw user input and unsanitized traces. Review the companion README against the tested workflow. Report failures directly. Only the control plane can accept M1.
