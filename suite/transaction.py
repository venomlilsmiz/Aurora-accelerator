"""Single-writer new-file transaction for private, isolated workspaces.

Open file descriptors pin created inodes during in-process rollback. After a
crash, even matching bytes/identity are only evidence for manual review.
"""
import os
import stat
from pathlib import Path
from hashlib import sha256
from journal import Journal
from safety import name_ok, private_dir, regular_fd, writer_lock

def digest(path):
    with os.fdopen(regular_fd(path), "rb") as stream:
        return sha256(stream.read()).hexdigest()

class Transaction:
    def __init__(self, workspace, journal_path=None):
        self.root = Path(workspace).absolute()
        self.created = []
        self.committed = False
        self.fd = None
        self.lock = None
        self.journal = Journal(journal_path) if journal_path is not None else None
        if self.journal and self.journal.path.absolute().parent != self.root:
            raise ValueError("Journal must be inside workspace")

    def __enter__(self):
        self.fd = private_dir(self.root)
        try:
            self.lock = writer_lock(self.fd)
            self.lock.__enter__()
            if self.journal:
                if self.journal.inspect()["state"] != "absent":
                    raise RuntimeError("Existing journal requires review")
                self.journal.append("begin")
            return self
        except BaseException:
            self._close()
            raise

    def _close(self):
        for _, _, fd in self.created:
            os.close(fd)
        self.created.clear()
        if self.lock:
            self.lock.__exit__(None, None, None)
            self.lock = None
        if self.fd is not None:
            os.close(self.fd)
            self.fd = None

    def install_new(self, source, name):
        if self.fd is None or self.committed:
            raise RuntimeError("Transaction not writable")
        if not name_ok(name) or name == ".aurora-writer.lock" or self.journal and name == self.journal.path.name:
            raise ValueError("Invalid destination name")
        try:
            os.stat(name, dir_fd=self.fd, follow_symlinks=False)
        except FileNotFoundError:
            pass
        else:
            raise FileExistsError(name)
        with os.fdopen(regular_fd(source), "rb") as stream:
            data = stream.read()
        expected = sha256(data).hexdigest()
        if self.journal:
            self.journal.append("intent", name=name, digest=expected)
        fd = regular_fd(name, os.O_RDWR | os.O_CREAT | os.O_EXCL, dir_fd=self.fd)
        self.created.append((name, expected, fd))
        with os.fdopen(os.dup(fd), "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.fsync(self.fd)
        os.lseek(fd, 0, os.SEEK_SET)
        with os.fdopen(os.dup(fd), "rb") as stream:
            if sha256(stream.read()).hexdigest() != expected:
                raise RuntimeError("Copied content failed verification")
        info = os.fstat(fd)
        if self.journal:
            self.journal.append("applied", name=name, digest=expected, device=info.st_dev, inode=info.st_ino)
        return self.root / name

    def commit(self):
        if self.fd is None or self.committed:
            raise RuntimeError("Transaction not writable")
        # A failed commit fsync may already have written the terminal record.
        # Never roll back after starting an uncertain commit.
        self.committed = True
        if self.journal:
            self.journal.append("commit")

    def rollback(self):
        if self.committed or self.fd is None:
            raise RuntimeError("Transaction not reversible")
        conflicts = []
        for name, expected, fd in reversed(self.created):
            try:
                s = os.stat(name, dir_fd=self.fd, follow_symlinks=False)
                original = os.fstat(fd)
                if not stat.S_ISREG(s.st_mode) or (s.st_dev, s.st_ino) != (original.st_dev, original.st_ino) or s.st_nlink != 1:
                    conflicts.append(name)
                    continue
                os.lseek(fd, 0, os.SEEK_SET)
                with os.fdopen(os.dup(fd), "rb") as stream:
                    if sha256(stream.read()).hexdigest() != expected:
                        conflicts.append(name)
                        continue
                os.unlink(name, dir_fd=self.fd)
                os.fsync(self.fd)
            except FileNotFoundError:
                continue
            except OSError:
                conflicts.append(name)
        if self.journal and not conflicts:
            self.journal.append("rollback")
        return conflicts

    def __exit__(self, exc_type, exc, tb):
        try:
            if not self.committed:
                conflicts = self.rollback()
                if conflicts:
                    raise RuntimeError("Manual recovery required: " + ", ".join(conflicts)) from exc
        finally:
            self._close()
        return False
