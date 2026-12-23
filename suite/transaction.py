"""In-memory rollback for newly created files in an isolated workspace.

Existing files are never replaced. This is not crash recovery.
"""
from pathlib import Path
from hashlib import sha256
from staging import backup_file
from journal import Journal

def digest(path):
    with path.open("rb") as stream:
        return sha256(stream.read()).hexdigest()

class Transaction:
    def __init__(self, workspace, journal_path=None):
        self.root = Path(workspace).resolve(strict=True)
        self.created = []
        self.committed = False
        self.journal = Journal(journal_path) if journal_path is not None else None

    def __enter__(self):
        if self.journal:
            if self.journal.inspect()['state'] != 'absent':
                raise RuntimeError('Existing journal requires review')
            self.journal.append('begin')
        return self

    def install_new(self, source, name):
        if self.committed:
            raise RuntimeError("Transaction already committed")
        if not name or Path(name).name != name or name in (".", ".."):
            raise ValueError("Invalid destination name")
        destination = self.root / name
        if destination.exists() or destination.is_symlink():
            raise FileExistsError(destination)
        expected = digest(Path(source))
        if self.journal:
            self.journal.append('intent', name=name, digest=expected)
        backup_file(source, destination)
        stat = destination.stat()
        self.created.append((destination, expected, stat.st_dev, stat.st_ino))
        if digest(destination) != expected:
            raise RuntimeError("Copied content failed verification")
        if self.journal:
            self.journal.append('applied', name=name, digest=expected, device=stat.st_dev, inode=stat.st_ino)
        return destination

    def commit(self):
        if self.journal:
            self.journal.append('commit')
        self.committed = True

    def rollback(self):
        conflicts = []
        for path, expected, device, inode in reversed(self.created):
            try:
                if path.is_symlink():
                    conflicts.append(str(path))
                elif path.exists():
                    if path.is_file() and (path.stat().st_dev, path.stat().st_ino) == (device, inode) and digest(path) == expected:
                        path.unlink()
                    else:
                        conflicts.append(str(path))
            except OSError:
                conflicts.append(str(path))
        if self.journal and not conflicts:
            self.journal.append('rollback')
        return conflicts

    def __exit__(self, exc_type, exc, tb):
        if not self.committed:
            conflicts = self.rollback()
            if conflicts:
                raise RuntimeError("Manual recovery required: " + ", ".join(conflicts)) from exc
        return False
