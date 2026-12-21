"""Standard-library bootstrap. Load HTTPX only in the private work directory."""

import hashlib
import os
import sys
from collections import deque
from collections.abc import Sequence
from importlib.abc import MetaPathFinder
from importlib.machinery import ModuleSpec, PathFinder, SourceFileLoader
from importlib.metadata import version
from pathlib import Path
from types import ModuleType
from typing import Final, Protocol, cast

DEMO = Path(__file__).absolute().parents[2]
ROOT = DEMO.parents[1]
HOST = "127.0.0.1"
BASE = "http://127.0.0.1:11434"
EMBED = "ollama/nomic-embed-text"
GENERATE = "ollama/qwen3.5:4b"
COLLECTION = "demo_policy"
# No runtime switch. Replacing this denial requires another reviewed G1.
TRANSPORT_VERIFIED: Final = False
_startup_valid: bool | None = None
PROBE_LOCK: Final = "9c6d48b07c26172103961bae4c18277be92e3a564b9b82bc1d9540daeac6b1dd"


def build_approved() -> bool:
    # No approved build exists. Neither a successful G1 probe nor the lock
    # fingerprint below is a dependency-security or live acceptance decision.
    return False


def model_access() -> bool:
    return (
        _startup_valid is True
        and all(
            os.environ.get(key) == BASE for key in ("OLLAMA_HOST", "OLLAMA_API_BASE")
        )
        and build_approved()
    )


def prepare() -> bool:
    global _startup_valid
    valid = all(
        os.environ.get(key, BASE) == BASE for key in ("OLLAMA_HOST", "OLLAMA_API_BASE")
    )
    for name in list(os.environ):
        if name.upper().endswith(
            ("_PROXY", "_TOKEN", "_KEY", "_SECRET")
        ) or name.upper().startswith(
            (
                "LITELLM",
                "OLLAMA",
                "LANGCHAIN",
                "LANGSMITH",
                "OTEL",
                "CHROMA",
                "OPENAI",
                "AWS_",
                "HF_",
                "UVICORN_",
                "SENTRY_",
            )
        ):
            del os.environ[name]
    os.environ.update(
        OLLAMA_HOST=BASE,
        OLLAMA_API_BASE=BASE,
        NO_PROXY=HOST,
        no_proxy=HOST,
        LITELLM_LOCAL_MODEL_COST_MAP="true",
        ANONYMIZED_TELEMETRY="False",
        HF_HUB_OFFLINE="1",
        TRANSFORMERS_OFFLINE="1",
        HF_HUB_DISABLE_TELEMETRY="1",
        OTEL_SDK_DISABLED="true",
        LANGCHAIN_TRACING_V2="false",
        PYTHON_DOTENV_DISABLED="1",
        TOKENIZERS_PARALLELISM="false",
    )
    _startup_valid = _startup_valid is not False and valid
    return _startup_valid


class _SyncSettings(Protocol):
    sync_transport: object


def install_transport() -> deque[tuple[str, int]]:
    """Configure LiteLLM at its first import, before it creates either HTTP client.

    Eagerly importing it would change the engine's cold embedding dispatch.
    A standard Python source loader executes the original package as-is, then
    sets its sync_transport setting before control returns to the importer.
    The returned observations contain only fixed paths and numeric statuses.
    """
    if (
        _startup_valid is not True
        or "litellm" in sys.modules
        or hashlib.sha256((DEMO / "uv.lock").read_bytes()).hexdigest() != PROBE_LOCK
        or version("litellm") != "1.114.2"
        or version("httpx") != "0.29.0"
        or version("httpcore") != "1.0.9"
    ):
        raise RuntimeError("Unverified transport installation")
    import httpx

    observed: deque[tuple[str, int]] = deque(maxlen=32)
    allowed = {BASE + path for path in ("/api/embed", "/api/generate", "/api/show")}

    class LocalTransport(httpx.HTTPTransport):
        def handle_request(self, request: httpx.Request) -> httpx.Response:
            if (
                request.method != "POST"
                or str(request.url) not in allowed
                or request.headers.get_list("host") != ["127.0.0.1:11434"]
                or any(
                    k in request.headers
                    for k in ("authorization", "proxy-authorization", "cookie")
                )
            ):
                observed.append(("denied", 0))
                raise httpx.UnsupportedProtocol(
                    "Non-local request denied", request=request
                )
            response = super().handle_request(request)
            observed.append((request.url.path, response.status_code))
            # HTTPX clients may follow redirects by default. Never hand a 3xx
            # response back to their redirect logic, even for the same URL.
            if 300 <= response.status_code < 400:
                response.close()
                raise httpx.RemoteProtocolError("Redirect denied", request=request)
            return response

    class ConfiguredPackage(SourceFileLoader):
        def exec_module(self, module: ModuleType) -> None:
            super().exec_module(module)
            if "module_level_client" in vars(module) or getattr(
                module, "force_ipv4", False
            ):
                raise ImportError("Unexpected LiteLLM client initialization")
            cast(_SyncSettings, module).sync_transport = LocalTransport(
                trust_env=False, retries=0
            )
            sys.meta_path.remove(finder)

    class FirstImport(MetaPathFinder):
        def find_spec(
            self,
            fullname: str,
            path: Sequence[str] | None = None,
            target: ModuleType | None = None,
        ) -> ModuleSpec | None:
            if fullname != "litellm":
                return None
            spec = PathFinder.find_spec(fullname, path, target)
            if (
                spec is None
                or not isinstance(spec.loader, SourceFileLoader)
                or not spec.origin
            ):
                raise ImportError("Expected installed LiteLLM source distribution")
            spec.loader = ConfiguredPackage(fullname, spec.origin)
            return spec

    finder = FirstImport()
    sys.meta_path.insert(0, finder)
    return observed
