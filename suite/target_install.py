"""Target-layout installer rehearsal. Does not adopt or alter any real home.

The same layout and no-replace publication primitives can be used by future
live adapters after device validation. Each component is a separate transaction;
a failure leaves the intent and any staged/backup folders for manual review.
"""
import ctypes
import json
import os
import stat
import tempfile
import uuid
from pathlib import Path
from safety import private_dir, regular_fd, writer_lock
from workspace import PACKAGES, ROOT, read_package, hash_bytes, select
from journal import valid_digest

TARGETS = {
    "Accelerator": ".local/share/aurora-suite/Accelerator",
    "Orbit": "homebrew/plugins/AuroraOrbit",
    "Glass": "homebrew/themes/Aurora Glass",
}
MARKER = ".aurora-target-rehearsal"
RECEIPT = ".aurora-component.json"
STATE = ".aurora-target-state.json"
PENDING = ".aurora-target-pending.json"

def rename_exclusive(src, dst, fd):
    # Linux renameat2: never overwrite even an empty competing directory.
    libc = ctypes.CDLL(None, use_errno=True)
    fn = getattr(libc, "renameat2", None)
    if fn is None:
        raise RuntimeError("Atomic no-replace rename unavailable")
    fn.argtypes = (ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint)
    fn.restype = ctypes.c_int
    if fn(fd, os.fsencode(src), fd, os.fsencode(dst), 1):
        code = ctypes.get_errno()
        raise OSError(code, os.strerror(code), str(dst))
    os.fsync(fd)

def write_exclusive(path, data):
    with os.fdopen(regular_fd(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL), "wb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())

def read_json(path):
    with os.fdopen(regular_fd(path), "r", encoding="utf-8") as stream:
        return json.load(stream)

def json_bytes(data):
    return json.dumps(data, sort_keys=True, indent=2).encode() + b"\n"

def sync_dir(path):
    fd = private_dir(path)
    try: os.fsync(fd)
    finally: os.close(fd)

def checked_dir(path):
    fd = private_dir(path)
    os.close(fd)
    return path

def mkdir_private(base, relative):
    current = base
    for part in Path(relative).parts:
        current = current / part
        current.mkdir(mode=0o700, exist_ok=True)
        checked_dir(current)

def nonce_ok(value):
    return isinstance(value, str) and len(value) == 32 and all(c in "0123456789abcdef" for c in value)

class TargetRehearsal:
    def __init__(self, root):
        self.root = Path(root).absolute()

    @classmethod
    def create(cls, parent):
        root = Path(tempfile.mkdtemp(prefix="aurora-target-rehearsal-", dir=parent))
        write_exclusive(root / MARKER, b"Aurora target rehearsal v1\n")
        write_exclusive(root / STATE, json_bytes({"schema": 1, "components": {}}))
        # All directories are new, private and under the marked rehearsal home.
        for target in TARGETS.values():
            mkdir_private(root, Path(target).parent)
        sync_dir(root)
        return cls(root)

    def _check(self):
        checked_dir(self.root)
        with os.fdopen(regular_fd(self.root / MARKER), "rb") as stream:
            if stream.read() != b"Aurora target rehearsal v1\n":
                raise ValueError("Not a target rehearsal home")

    def _target(self, component):
        target = self.root / TARGETS[component]
        parent = self.root
        for part in Path(TARGETS[component]).parts[:-1]:
            parent = checked_dir(parent / part)
        return target

    def _state(self):
        state = read_json(self.root / STATE)
        if not isinstance(state, dict) or state.get("schema") != 1 or set(state) != {"schema", "components"} or not isinstance(state["components"], dict) or set(state["components"]) - TARGETS.keys():
            raise ValueError("Invalid target registry")
        for name, record in state["components"].items():
            if not isinstance(record, dict) or set(record) != {"nonce", "package_sha256", "files", "device", "inode"} or not nonce_ok(record["nonce"]) or not valid_digest(record["package_sha256"]) or not isinstance(record["files"], dict) or set(record["files"]) != set(PACKAGES[name][2]) or not all(valid_digest(v) for v in record["files"].values()) or any(type(record[k]) is not int or record[k] < 0 for k in ("device", "inode")):
                raise ValueError("Invalid target ownership")
        return state

    def _publish(self, data):
        fd, filename = tempfile.mkstemp(prefix=".target-state-", dir=self.root)
        with os.fdopen(fd, "wb") as stream:
            stream.write(json_bytes(data))
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(filename, self.root / STATE)
        sync_dir(self.root)

    def _verify(self, target, record):
        checked_dir(target)
        s = target.stat()
        if (s.st_dev, s.st_ino) != (record["device"], record["inode"]):
            raise ValueError("Target identity changed; manual review required")
        if read_json(target / RECEIPT) != record:
            raise ValueError("Target receipt differs from registry")
        observed = set()
        expected_dirs = {parent.as_posix() for name in record["files"] for parent in Path(name).parents if parent != Path(".")}
        observed_dirs = set()
        for directory, dirs, files in os.walk(target, followlinks=False):
            for name in dirs:
                child = checked_dir(Path(directory) / name)
                observed_dirs.add(child.relative_to(target).as_posix())
            for name in files:
                file = Path(directory) / name
                relative = file.relative_to(target).as_posix()
                observed.add(relative)
                if relative == RECEIPT:
                    continue
                with os.fdopen(regular_fd(file), "rb") as stream:
                    if hash_bytes(stream.read()) != record["files"].get(relative):
                        raise ValueError("Target includes a changed or unowned file")
        if observed_dirs != expected_dirs or observed != set(record["files"]) | {RECEIPT}:
            raise ValueError("Target is incomplete")

    def _stage(self, target, version, files):
        stage = Path(tempfile.mkdtemp(prefix=".aurora-stage-", dir=target.parent))
        for name, contents in files.items():
            path = stage / name
            mkdir_private(stage, Path(name).parent)
            write_exclusive(path, contents)
        info = stage.stat()
        record = {"nonce": uuid.uuid4().hex, "package_sha256": version, "files": {k: hash_bytes(v) for k,v in files.items()},
                  "device": info.st_dev, "inode": info.st_ino}
        write_exclusive(stage / RECEIPT, json_bytes(record))
        for directory, _, _ in os.walk(stage, topdown=False):
            sync_dir(directory)
        self._verify(stage, record)
        return stage, record

    def status(self):
        self._check()
        fd = private_dir(self.root)
        try:
            with writer_lock(fd):
                state = self._state()
                if os.path.lexists(self.root / PENDING):
                    return {"state": "manual_review", "components": state["components"]}
                for name, record in state["components"].items():
                    self._verify(self._target(name), record)
                return {"state": "ready", "components": state["components"]}
        finally:
            os.close(fd)

    def action(self, action, components, directory=ROOT / "packages"):
        if action not in ("install", "update", "remove"):
            raise ValueError("Unknown action")
        names = select(components)
        self._check()
        fd = private_dir(self.root)
        try:
            with writer_lock(fd):
                if os.path.lexists(self.root / PENDING):
                    raise RuntimeError("Interrupted operation requires manual review")
                state = self._state()
                # Preflight all selections before applying any component.
                prepared = {}
                for name in names:
                    target = self._target(name)
                    record = state["components"].get(name)
                    if record:
                        self._verify(target, record)
                    elif os.path.lexists(target):
                        raise FileExistsError("Unmanaged component exists: " + name)
                    if action == "update" and not record:
                        raise ValueError("Update requires an installed component")
                    if action != "remove":
                        version, files = read_package(name, directory)
                        if record and record["package_sha256"] == version:
                            continue
                        if record and action == "install":
                            raise ValueError("Use Update for an existing component")
                        prepared[name] = (target, record, version, files)
                    elif record:
                        prepared[name] = (target, record, None, None)
                for name, (target, old, version, files) in prepared.items():
                    stage, new = self._stage(target, version, files) if files is not None else (None, None)
                    backup = ".aurora-backup-" + uuid.uuid4().hex if old else None
                    intent = {"action": action, "component": name, "target": TARGETS[name], "old": old, "new": new,
                              "stage": stage.name if stage else None, "backup": backup}
                    write_exclusive(self.root / PENDING, json_bytes(intent))
                    sync_dir(self.root)
                    parent_fd = private_dir(target.parent)
                    try:
                        if old:
                            self._verify(target, old)
                            rename_exclusive(target.name, backup, parent_fd)
                        if stage:
                            rename_exclusive(stage.name, target.name, parent_fd)
                            self._verify(target, new)
                        if new:
                            state["components"][name] = new
                        else:
                            state["components"].pop(name)
                        self._publish(state)
                        (self.root / PENDING).unlink()
                        sync_dir(self.root)
                    finally:
                        os.close(parent_fd)
                return state
        finally:
            os.close(fd)
