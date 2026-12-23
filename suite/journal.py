"""Durable intent journal for a private, single-writer Aurora workspace."""
import json
import os
from pathlib import Path

class Journal:
    def __init__(self, path):
        self.path = Path(path)

    def append(self, event, **details):
        if event not in {"begin", "intent", "applied", "commit", "rollback"}:
            raise ValueError("Unknown journal event")
        record = json.dumps({"event": event, **details}, separators=(",", ":")) + "\n"
        flags = os.O_WRONLY | os.O_APPEND | os.O_CREAT | os.O_NOFOLLOW
        fd = os.open(self.path, flags, 0o600)
        with os.fdopen(fd, "a", encoding="utf-8") as stream:
            stream.write(record)
            stream.flush()
            os.fsync(stream.fileno())
        fd = os.open(self.path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)

    def inspect(self):
        if self.path.is_symlink():
            raise ValueError("Refusing symbolic link")
        if not self.path.exists():
            return {"state": "absent", "records": []}
        records = []
        with self.path.open(encoding="utf-8") as stream:
            for line in stream:
                try:
                    if not line.endswith("\n"):
                        raise ValueError("Incomplete record")
                    item = json.loads(line)
                    if not isinstance(item, dict) or item.get("event") not in {"begin", "intent", "applied", "commit", "rollback"}:
                        raise ValueError("Invalid event")
                    records.append(item)
                except ValueError:
                    return {"state": "manual_review", "records": records}
        state = "unfinished"
        if records and records[-1]["event"] in {"commit", "rollback"}:
            state = records[-1]["event"]
        return {"state": state, "records": records}
