# Docpipe Maestro Studio

Studio is a single-user Linux companion for the checked-out Docpipe Maestro engine. It serves a local Dashboard and Query view without a JavaScript build.

**Live model operations are blocked in this revision.** The Dashboard, installed engine identity, collection inspection, query editor and controls work. Setup, retrieval and generation fail closed. No process setting, report, URL option or UI control enables them.

## Start the application

Use a trusted checkout, Git, uv and CPython 3.12. Run these preparation commands from the repository root in a clean shell. Installing dependencies may require network access.

```bash
unset UV_PROJECT_ENVIRONMENT PYTHONPATH VIRTUAL_ENV
uv lock --project examples/demo --check
uv sync --project examples/demo --locked --python 3.12 --group dev
```

Launch from the root after preparation.

```bash
UV_OFFLINE=1 uv run --project examples/demo --locked python -m docpipe_maestro_demo
```

Open [Studio on loopback](http://127.0.0.1:8766). From this directory use `UV_OFFLINE=1 uv run --locked python -m docpipe_maestro_demo`. Append `--port 8877` if necessary. Only decimal ports 1024–65535 other than 11434 are accepted. Leave occupied ports alone. Stop the instance you started with Ctrl+C. One worker owns the store for its lifetime, even on an alternate port.

[Dashboard screenshot](reports/dashboard.png) · [Query screenshot](reports/query.png) · [Local review archive](reports/review_bundle.zip). These local artifacts are generated during verification and excluded from Git.

## Read the Dashboard

Live · Local identifies the running companion. Local-only mode is locked. The public samples use no PII policy. Do not enter personal data, credentials or sensitive questions. Studio has no authentication. Host and Origin checks protect the loopback interface against browser cross-origin use. Other software under the same account must be trusted. The app keeps no chat history. Disconnecting does not cancel engine work. If an outcome is unknown or another operation is busy, wait and select **Refresh status** before deciding whether to retry.

The separate store is `examples/demo/.demo-data/store/`. A private receipt and Linux lock protect its ownership. An empty Dashboard reports zeros only after public status succeeds. A failed integrity check requires local review. Preserve the files and receipt. Studio cannot adopt, repair, reindex or reset a store.

## Tested workflow and limitations

The following operations were exercised inside isolated tests using the real public engine, ChromaDB and controlled loopback responses. Live acceptance is pending.

1. Choose **Initialize sample collection**, review the five public filenames and confirm. Only this operation stages and ingests the hash-checked POLICY fixtures into `demo_policy`. A repeat skips unchanged inputs. A verified partial collection may be retried explicitly.
2. Select **Go to Query**. Choose the suggested leave question or enter a draft. **Retrieve evidence** supports hybrid or vector search and parent or fragment inspection. Threshold applies to child matches. The limit caps final results. Scores describe ranking. A missing generation model leaves retrieval available.
3. **Generate answer** requires full parent sections. It retrieves afresh and displays ordered evidence, generation metrics, truncation and any failure together. Context ordinals indicate input order. Check claims against the returned text.
4. In the controlled test, hybrid retrieval for `???` returned no evidence. The public answer function returned “Not found in the provided context.” without a completion. A separate positive control returned identical text with evidence and one completion.

The companion lock resolved LiteLLM 1.114.2. In a separate network namespace the legacy fallback, generation and warm embedding paths followed 301, 302, 303, 307 and 308 redirects. The public engine exposes no verified way to disable all those hops. Studio blocks even the readiness probe. The user’s Ollama service and models were left untouched. Live verification requires a reviewed transport fix, a fresh locked recheck, independently enforced network isolation and a dedicated cloud-disabled Ollama at `127.0.0.1:11434` with `nomic-embed-text` and `qwen3.5:4b` already available. Studio never pulls models. An offline uv flag controls uv only.

ChromaDB 1.5.9 changed its SQLite write-lock page and counters on fresh process open. The integrity check allows only the reviewed byte pattern and matched counter changes, with a conservative limit of 127 lock rows. Unknown layouts block access. A dependency or layout change requires fresh lifecycle evidence.

## Reproduce controlled checks

From this directory, prepare Chromium separately with `uv run --locked python -m playwright install chromium`. Install system prerequisites for Chromium, strace, iproute2 and unprivileged user and network namespaces. The test wrapper creates a fresh network namespace, brings up only loopback, checks route denial and uses disposable directories. If namespace creation is unavailable, the probes must remain blocked. Never run controlled model listeners on the host network.

```bash
uv run --no-sync ruff format --check .
uv run --no-sync ruff check .
uv run --no-sync ruff check --select S src scripts
uv run --no-sync mypy --strict src scripts tests
scripts/isolated.sh python scripts/verify.py install
scripts/isolated.sh pytest -v tests/integration/test_transport.py
scripts/isolated.sh pytest -v tests/integration/test_store_lifecycle.py
scripts/isolated.sh pytest -v --junitxml=reports/companion-tests.xml --cov=docpipe_maestro_demo --cov-branch --cov-fail-under=80 --cov-report=term-missing --cov-report=json:reports/companion-coverage.json
scripts/isolated.sh python scripts/verify.py companion
```

The transport test checks that the assessment ran and that Studio denies unverified traffic. Read the separate G1 decision in `reports/transport.json`. A passing test run alone cannot authorize live operations.

See the [acceptance guide](../../specs/016-interactive-frontend/quickstart.md) for engine checks and the remaining controlled live procedures. The current root source archive includes companion files. Root formatting and dependency audit also have outstanding findings. No release or M1 approval is implied.
