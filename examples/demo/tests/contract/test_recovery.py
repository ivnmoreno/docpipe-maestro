import pytest
import yaml
from openapi_spec_validator import validate as validate_document
from starlette.testclient import TestClient

from tests.conftest import CANARY, validate
from tests.support.loopback import DEMO


def test_spec() -> None:
    validate_document(
        yaml.safe_load(
            (
                DEMO.parents[1]
                / "specs/016-interactive-frontend/contracts/openapi.yaml"
            ).read_text()
        )
    )


def test_errors(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    import docpipe_maestro as dp

    from docpipe_maestro_demo import engine

    for kind, code in [
        (dp.PiiBlockedError, "policy_blocked"),
        (dp.ModelMismatchError, "model_mismatch"),
        (dp.MissingExtraError, "missing_extra"),
        (dp.MissingCredentialError, "credential_error"),
        (dp.UnsupportedFormatError, "unsupported_format"),
        (dp.RegistryError, "registry_error"),
        (dp.DocpipeError, "engine_error"),
        (RuntimeError, "internal_error"),
    ]:

        def bad(*args: object, kind: type[Exception] = kind) -> None:
            raise kind(CANARY)

        monkeypatch.setattr(engine, "status", bad)
        assert validate(client.get("/api/v1/collection"))["error"]["code"] == code
        if code == "model_mismatch":
            assert (
                validate(client.get("/api/v1/preflight"))["collection_state"]
                == "model_mismatch"
            )


def test_methods(client: TestClient) -> None:
    for name in ["setup", "retrieve", "ask", "health", "collection", "preflight"]:
        path = "/api/v1/" + name
        r = client.put(path)
        assert r.status_code == 405 and r.headers["allow"] in ("GET", "POST")
        assert (
            validate(
                client.get(path, headers={"origin": "null"})
                if name in ("health", "collection", "preflight")
                else client.post(path, headers={"origin": "null"})
            )["error"]["code"]
            == "forbidden"
        )
