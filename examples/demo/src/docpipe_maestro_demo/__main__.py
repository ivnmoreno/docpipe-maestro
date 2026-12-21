import logging
import os
import socket
import sys
from importlib.util import find_spec
from pathlib import Path

from . import config
from .operations import instance, trusted


def verify_project() -> None:
    trusted(config.DEMO)
    spec = find_spec("docpipe_maestro")
    if (
        sys.version_info[:2] != (3, 12)
        or Path(sys.prefix) != config.DEMO / ".venv"
        or not spec
        or spec.origin != str(config.ROOT / "src/docpipe_maestro/__init__.py")
    ):
        raise ValueError("wrong installation")
    trusted(Path(spec.origin))


def port_number(args: list[str]) -> int:
    if not args:
        return 8766
    if (
        len(args) != 2
        or args[0] != "--port"
        or not args[1].isascii()
        or not args[1].isdigit()
    ):
        raise ValueError
    port = int(args[1])
    if not 1024 <= port <= 65535 or port == 11434:
        raise ValueError
    return port


def main() -> None:
    os.umask(0o077)
    try:
        port = port_number(sys.argv[1:])
    except ValueError:
        sys.exit("Use --port 1024–65535, excluding 11434.")
    try:
        verify_project()
    except (ValueError, OSError):
        sys.exit("Use the locked Studio environment.")
    valid = config.prepare()
    with socket.socket() as sock:
        try:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.bind((config.HOST, port))
            sock.listen()
        except OSError:
            sys.exit(f"Port {port} is occupied or unavailable. Choose another --port.")
        try:
            with instance(config.DEMO / ".demo-data") as root:
                os.chdir(root / "work")
                os.environ["HOME"] = str(root / "work")
                logging.disable(logging.CRITICAL)
                if valid:
                    try:
                        config.install_transport()
                    except (OSError, ImportError, RuntimeError):
                        if config.build_approved():
                            raise
                        print(
                            "Unverified installation. Model traffic blocked.",
                            file=sys.stderr,
                        )
                import uvicorn

                from .app import create

                app = create(root, port)
                if not valid:
                    print(
                        "Unsafe inherited Ollama endpoint. Model traffic blocked.",
                        file=sys.stderr,
                    )
                server = uvicorn.Server(
                    uvicorn.Config(
                        app,
                        host=config.HOST,
                        port=port,
                        workers=1,
                        proxy_headers=False,
                        access_log=False,
                        ws="none",
                        log_config=None,
                        server_header=False,
                    )
                )
                print(f"Studio at http://{config.HOST}:{port}", flush=True)
                server.run(sockets=[sock])
        except KeyboardInterrupt:
            return
        except BlockingIOError:
            sys.exit("Studio is already running. Use the existing instance.")
        except Exception:
            sys.exit(
                "Studio startup failed. Verify the locked installation and private storage."
            )


if __name__ == "__main__":
    main()
