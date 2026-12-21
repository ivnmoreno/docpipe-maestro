"""Receipt and opaque file checks only. Studio never opens a database directly."""

import hashlib
import json
import os
import re
from importlib.metadata import version
from pathlib import Path
from typing import Any

from .config import COLLECTION, DEMO
from .fixtures import INVENTORY
from .operations import private, trusted

LOCK = "9c6d48b07c26172103961bae4c18277be92e3a564b9b82bc1d9540daeac6b1dd"
FILES = {"chroma.sqlite3", "lexical/demo_policy.db", "manifests/demo_policy.json"}
INDEX = {
    "length.bin",
    "index_metadata.pickle",
    "data_level0.bin",
    "header.bin",
    "link_lists.bin",
}


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def check(valid: bool) -> None:
    if not valid:
        raise ValueError("unverified store")


def stable_bytes(data: bytes) -> bytes:
    # G2, Chroma 1.5.9 only. Fresh process open appends one identical
    # acquire_write record. Accept only the measured single-page layout.
    page = data[12288:16384]
    check(len(page) == 4096 and data[:16] == b"SQLite format 3\0")
    count = page[4]
    check(1 <= count <= 127)
    expected = bytearray(4096)
    expected[0] = 13
    expected[4] = count
    for i in range(1, count + 1):
        offset = 4096 - 5 * i
        expected[6 + i * 2 : 8 + i * 2] = offset.to_bytes(2)
        expected[offset : offset + 5] = bytes((3, i, 3, 0, 9))
    expected[5:7] = offset.to_bytes(2)
    counter = int.from_bytes(data[24:28])
    check(page == expected and data[24:28] == data[92:96] and counter >= count)
    return (
        data[:24]
        + (counter - count).to_bytes(4)
        + data[28:92]
        + data[96:12288]
        + data[16384:]
    )


def inventory(root: Path, phase: str) -> dict[str, str]:
    store = root / "store"
    private(store, True)
    if phase == "empty":
        check(not any(store.iterdir()))
        return {}
    dirs = set(os.listdir(store)) - {"manifests", "lexical", "chroma.sqlite3"}
    check(len(dirs) == 1)
    index = dirs.pop()
    check(re.fullmatch("[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}", index) is not None)
    for folder in ("manifests", "lexical", index):
        private(store / folder, True)
    allowed = FILES | {index + "/" + f for f in INDEX}
    check(
        {str(x.relative_to(store)) for x in store.glob("*/*")} | {"chroma.sqlite3"}
        == allowed
    )
    out = {}
    for name in sorted(allowed):
        file = store / name
        private(file)
        data = file.read_bytes()
        out[name] = digest(stable_bytes(data) if name == "chroma.sqlite3" else data)
    return out


def receipt(phase: str, files: dict[str, str]) -> dict[str, Any]:
    return dict(
        version=1,
        collection=COLLECTION,
        inventory_version=digest(json.dumps(INVENTORY, sort_keys=True).encode()),
        phase=phase,
        files=sorted(files),
        digests=files,
    )


def save(root: Path, phase: str, files: dict[str, str]) -> None:
    tmp = root / "owner.new"
    with os.fdopen(
        os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600), "w"
    ) as f:
        json.dump(receipt(phase, files), f, sort_keys=True)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, root / "owner.json")
    fd = os.open(root, os.O_DIRECTORY | os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def initialize(root: Path) -> None:
    for folder in ("work", "store"):
        (root / folder).mkdir(mode=0o700)
    save(root, "empty", {})


def reserve(root: Path) -> None:
    private(root, True)
    trusted(root)
    check(set(os.listdir(root)) == {"work", "store", "instance.lock", "owner.json"})
    private(root / "instance.lock")
    private(root / "owner.json")
    private(root / "work", True)
    check(not any((root / "work").iterdir()))


def verify(root: Path) -> str:
    reserve(root)
    check(
        version("chromadb") == "1.5.9"
        and digest((DEMO / "uv.lock").read_bytes()) == LOCK
    )
    raw = (root / "owner.json").read_text()
    obj = json.loads(raw)
    phase = obj.get("phase") if isinstance(obj, dict) else None
    if not isinstance(phase, str) or phase not in ("empty", "partial", "ready"):
        raise ValueError
    check(raw == json.dumps(receipt(phase, inventory(root, phase)), sort_keys=True))
    return phase


def begin(root: Path) -> None:
    phase = verify(root)
    save(root, "initializing", inventory(root, phase))


def commit(root: Path, phase: str) -> None:
    reserve(root)
    save(root, phase, inventory(root, phase))
