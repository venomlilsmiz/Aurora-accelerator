"""Read-only recovery assessment. Never deletes ambiguous files."""
from pathlib import Path
from journal import Journal
from transaction import digest

def _matches(path, expected):
    try:
        return digest(path) == expected
    except (OSError, ValueError):
        return False

def assess(workspace, journal_path):
    root = Path(workspace).resolve(strict=True)
    report = Journal(journal_path).inspect()
    actions = []
    if report["state"] != "unfinished":
        return {"state": report["state"], "files": actions}
    applied = {item.get("name"): item for item in report["records"] if item["event"] == "applied"}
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
        elif path.is_file() and path.stat().st_nlink == 1 and _matches(path, item.get("digest")):
            proof = applied.get(name, {})
            stat = path.stat()
            if (proof.get("device"), proof.get("inode"), proof.get("digest")) == (stat.st_dev, stat.st_ino, item.get("digest")):
                status = "recorded_identity_matches_review_required"
            else:
                status = "matching_content_review_ownership"
        else:
            status = "conflict"
        actions.append({"name": name, "status": status})
    return {"state": "manual_review", "files": actions}
