"""Atomic component ownership records; not a live installation journal."""
import json
import os
import tempfile
from pathlib import Path

COMPONENTS = {"Accelerator", "Orbit", "Glass"}

def load(path):
    path = Path(path)
    if path.is_symlink():
        raise ValueError("Refusing symbolic link")
    if not path.exists():
        return {"schema": 1, "components": {}}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("schema") != 1 or not isinstance(data.get("components"), dict):
        raise ValueError("Invalid ownership record")
    if set(data["components"]) - COMPONENTS:
        raise ValueError("Unknown component in record")
    return data

def save(path, data):
    path = Path(path)
    if path.is_symlink():
        raise ValueError("Refusing symbolic link")
    if data.get("schema") != 1 or not isinstance(data.get("components"), dict) or set(data["components"]) - COMPONENTS:
        raise ValueError("Invalid ownership record")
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
    return {"schema": 1, "components": {**data["components"], component: {"version": version, "files": dict(files)}}}
