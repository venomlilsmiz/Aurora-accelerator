"""Read-only recovery assessment. Never deletes ambiguous files."""
from pathlib import Path
from journal import Journal
from transaction import digest

def assess(workspace, journal_path):
    root = Path(workspace).resolve(strict=True)
    report = Journal(journal_path).inspect()
    actions = []
    if report["state"] != "unfinished":
        return {"state": report["state"], "files": actions}
    for item in report["records"]:
        if item["event"] != "intent":
            continue
        name = item.get("name")
        if not isinstance(name, str) or not name or Path(name).name != name or name in (".", ".."):
            return {"state": "manual_review", "files": []}
        path = root / name
        if path.is_symlink():
            status = "conflict"
        elif not path.exists():
            status = "absent"
        elif path.is_file() and digest(path) == item.get("digest"):
            status = "matching_content_review_ownership"
        else:
            status = "conflict"
        actions.append({"name": name, "status": status})
    return {"state": "manual_review", "files": actions}
