import docpipe_maestro as dp

from .schemas import Problem

CHECK = "Check readiness and refresh status."
REVIEW = "Request a local integrity review before continuing."
ERRORS = {
    "forbidden": (
        403,
        "This request is outside Studio.",
        "Open the displayed loopback address.",
    ),
    "locality_blocked": (
        403,
        "Model traffic is blocked.",
        "The installed transport cannot guarantee local-only requests. A reviewed transport fix is required.",
    ),
    "policy_blocked": (
        403,
        "The policy blocked this operation.",
        "Check the local policy.",
    ),
    "not_found": (404, "Unknown address.", "Return to Dashboard."),
    "method_not_allowed": (405, "Unsupported method.", "Return to Dashboard."),
    "busy": (
        409,
        "Another operation is running.",
        "Wait for it to finish, then refresh status.",
    ),
    "setup_required": (
        409,
        "The sample is incomplete.",
        "Initialize the sample collection on Dashboard.",
    ),
    "unsafe_store": (409, "Storage integrity could not be verified.", REVIEW),
    "model_mismatch": (409, "The collection uses a different embedding model.", REVIEW),
    "sample_invalid": (
        409,
        "The sample inventory has changed.",
        "Verify all five tracked files.",
    ),
    "too_large": (413, "Request exceeds 16 KiB.", "Shorten the question."),
    "unsupported_media": (415, "Expected UTF-8 JSON.", "Send a JSON object."),
    "invalid_request": (
        422,
        "Invalid request.",
        "Check the question and search options.",
    ),
    "service_unavailable": (
        503,
        "Ollama is unavailable or returned invalid data.",
        "Check the local service and refresh status.",
    ),
    "embedding_missing": (
        503,
        "Embedding model missing.",
        "Prepare nomic-embed-text locally and refresh.",
    ),
    "generation_missing": (
        503,
        "Generation model missing.",
        "Prepare qwen3.5:4b locally. Retrieval remains available.",
    ),
    "status_unavailable": (
        503,
        "Status unavailable.",
        "Check storage permissions and refresh.",
    ),
    "missing_extra": (
        500,
        "A dependency is missing.",
        "Verify the locked installation.",
    ),
    "credential_error": (
        500,
        "The engine reported a credential problem.",
        "Check the local configuration outside Studio.",
    ),
    "registry_error": (
        500,
        "A component is unavailable.",
        "Verify the locked installation.",
    ),
    "unsupported_format": (
        500,
        "Unsupported document format.",
        "Verify the sample files.",
    ),
    "engine_error": (500, "The engine could not complete this operation.", CHECK),
    "internal_error": (500, "The operation failed.", CHECK),
}


class Failure(Exception):
    def __init__(self, code: str):
        super().__init__(code)
        self.status, message, action = ERRORS[code]
        self.problem = Problem(code=code, message=message, action=action)


def classify(exc: Exception) -> Failure:
    if isinstance(exc, Failure):
        return exc
    for kind, code in [
        (dp.PiiBlockedError, "policy_blocked"),
        (dp.ModelMismatchError, "model_mismatch"),
        (dp.MissingExtraError, "missing_extra"),
        (dp.RegistryError, "registry_error"),
        (dp.MissingCredentialError, "credential_error"),
        (dp.UnsupportedFormatError, "unsupported_format"),
        (dp.DocpipeError, "engine_error"),
    ]:
        if isinstance(exc, kind):
            return Failure(code)
    return Failure("internal_error")
