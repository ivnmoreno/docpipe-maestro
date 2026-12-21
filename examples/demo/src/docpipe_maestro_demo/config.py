"""Standard library only. Configure before any dependency import."""

import os
from pathlib import Path
from typing import Final

DEMO = Path(__file__).absolute().parents[2]
ROOT = DEMO.parents[1]
HOST = "127.0.0.1"
BASE = "http://127.0.0.1:11434"
EMBED = "ollama/nomic-embed-text"
GENERATE = "ollama/llama3.2"
COLLECTION = "demo_policy"
# No runtime switch. Replacing this denial requires another reviewed G1.
TRANSPORT_VERIFIED: Final = False


def prepare() -> bool:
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
    return valid
