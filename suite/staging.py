"""Conservative staging and backup primitives in private workspaces."""
from pathlib import Path
import shutil
import tempfile
import os
from contextlib import contextmanager
from safety import name_ok, private_dir, regular_fd

@contextmanager
def staging_area(parent):
    with tempfile.TemporaryDirectory(prefix=".aurora-stage-", dir=parent) as directory:
        yield Path(directory)

def backup_file(source, destination):
    """Exclusive copy; preserve any uncertain partial file for manual review."""
    source, destination = Path(source), Path(destination)
    parent_fd = private_dir(destination.parent)
    try:
        with os.fdopen(regular_fd(source), "rb") as original:
            fd = regular_fd(destination.name, os.O_WRONLY | os.O_CREAT | os.O_EXCL, dir_fd=parent_fd)
            with os.fdopen(fd, "wb") as backup:
                shutil.copyfileobj(original, backup)
                backup.flush()
                os.fsync(backup.fileno())
            os.fsync(parent_fd)
    finally:
        os.close(parent_fd)
    return destination

def stage_file(source, stage, name):
    if not name_ok(name):
        raise ValueError("Invalid staged filename")
    return backup_file(source, Path(stage) / name)
