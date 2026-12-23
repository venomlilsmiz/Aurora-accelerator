"""Durable intent journal. Invalid or incomplete state is always manual review."""
import json
import os
import re
from pathlib import Path
from safety import name_ok, regular_fd

def valid_digest(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None

def validated_state(records):
    if not records or records[0] != {"event": "begin"}:
        return "manual_review"
    intents, applied = {}, set()
    for i, item in enumerate(records[1:], 1):
        if not isinstance(item, dict):
            return "manual_review"
        event = item.get("event")
        if event in ("commit", "rollback"):
            if i != len(records)-1 or set(item) != {"event"}:
                return "manual_review"
            if event == "commit" and set(intents) != applied:
                return "manual_review"
            return event
        name, digest = item.get("name"), item.get("digest")
        if not name_ok(name) or not valid_digest(digest):
            return "manual_review"
        if event == "intent" and set(item) == {"event", "name", "digest"} and name not in intents:
            intents[name] = digest
        elif event == "applied" and set(item) == {"event", "name", "digest", "device", "inode"} and name in intents and intents[name] == digest and name not in applied and all(type(item[k]) is int and item[k] >= 0 for k in ("device", "inode")):
            applied.add(name)
        else:
            return "manual_review"
    return "unfinished"

class Journal:
    def __init__(self, path):
        self.path = Path(path)

    def append(self, event, **details):
        current = self.inspect()
        records = current["records"] + [{"event": event, **details}]
        if current["state"] == "manual_review" or validated_state(records) == "manual_review":
            raise ValueError("Invalid journal transition")
        record = json.dumps(records[-1], separators=(",", ":")) + "\n"
        flags = os.O_WRONLY | os.O_APPEND | os.O_CREAT
        if event == "begin":
            flags |= os.O_EXCL
        fd = regular_fd(self.path, flags)
        with os.fdopen(fd, "a", encoding="utf-8") as stream:
            stream.write(record)
            stream.flush()
            os.fsync(stream.fileno())
        fd = os.open(self.path.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)

    def inspect(self):
        records = []
        try:
            fd = regular_fd(self.path)
        except FileNotFoundError:
            return {"state": "absent", "records": []}
        except (OSError, ValueError):
            return {"state": "manual_review", "records": []}
        try:
            with os.fdopen(fd, encoding="utf-8") as stream:
                for line in stream:
                    if not line.endswith("\n"):
                        raise ValueError("Incomplete record")
                    records.append(json.loads(line))
        except (UnicodeError, ValueError, OSError):
            return {"state": "manual_review", "records": records}
        return {"state": validated_state(records), "records": records}
