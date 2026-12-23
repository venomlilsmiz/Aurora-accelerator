"""Private workspace primitives. Linux only; never use with live Steam paths."""
import os
import stat
import fcntl
from contextlib import contextmanager
from pathlib import Path

def name_ok(name):
    return isinstance(name, str) and bool(name) and name not in (".", "..") and "/" not in name and "\\" not in name and "\x00" not in name

def private_dir(path):
    path = Path(path)
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    s = os.fstat(fd)
    if s.st_uid != os.getuid() or s.st_mode & 0o077:
        os.close(fd)
        raise ValueError("Workspace must be a private, user-owned directory")
    return fd

def regular_fd(path, flags=os.O_RDONLY, mode=0o600, *, dir_fd=None):
    fd = os.open(path, flags | os.O_NOFOLLOW | os.O_NONBLOCK, mode, dir_fd=dir_fd)
    s = os.fstat(fd)
    if not stat.S_ISREG(s.st_mode) or s.st_uid != os.getuid() or s.st_nlink != 1:
        os.close(fd)
        raise ValueError("Expected a singly linked, user-owned regular file")
    return fd

@contextmanager
def writer_lock(root_fd):
    fd = regular_fd(".aurora-writer.lock", os.O_RDWR | os.O_CREAT, dir_fd=root_fd)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield
    finally:
        os.close(fd)
