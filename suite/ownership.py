"""Atomic component ownership records; not a live installation journal."""
import json
import os
import tempfile
from pathlib import Path, PurePosixPath
from journal import valid_digest
from safety import regular_fd

COMPONENTS = {"Accelerator", "Orbit", "Glass"}

def validate(data):
    if not isinstance(data, dict) or set(data) != {"schema", "components"} or data.get("schema") != 1 or not isinstance(data["components"], dict) or set(data["components"]) - COMPONENTS:
        raise ValueError("Invalid ownership record")
    for item in data["components"].values():
        if not isinstance(item, dict) or set(item) != {"version", "files"} or not isinstance(item["version"], str) or not item["version"].strip() or not isinstance(item["files"], dict):
            raise ValueError("Invalid component ownership")
        for name, digest in item["files"].items():
            if not isinstance(name, str) or not name or "\\" in name or "\x00" in name or PurePosixPath(name).is_absolute() or any(x in ("", ".", "..") for x in name.split("/")) or not valid_digest(digest):
                raise ValueError("Invalid owned file")
    return data

def load(path):
    path = Path(path)
    if path.is_symlink():
        raise ValueError("Refusing symbolic link")
    if not path.exists():
        return {"schema": 1, "components": {}}
    with os.fdopen(regular_fd(path), "r", encoding="utf-8") as stream:
        return validate(json.load(stream))

def save(path, data):
    path = Path(path)
    if path.is_symlink():
        raise ValueError("Refusing symbolic link")
    validate(data)
    fd, name = tempfile.mkstemp(prefix=".aurora-record-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(data, stream, indent=2, sort_keys=True)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, path)
        directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        if os.path.exists(name):
            os.unlink(name)

def record_component(data, component, version, files):
    if component not in COMPONENTS:
        raise ValueError("Unknown component")
    validate(data)
    return validate({"schema": 1, "components": {**data["components"], component: {"version": version, "files": dict(files)}}})
