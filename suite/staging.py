"""Conservative staging and backup primitives for Aurora.
No privileged operations or changes to live Steam files.
"""
from pathlib import Path
import shutil
import tempfile
import os
from contextlib import contextmanager

@contextmanager
def staging_area(parent):
    parent = Path(parent)
    with tempfile.TemporaryDirectory(prefix=".aurora-stage-", dir=parent) as directory:
        yield Path(directory)

def backup_file(source, destination):
    """Create a backup without overwriting an existing backup."""
    source, destination = Path(source), Path(destination)
    if source.is_symlink() or not source.is_file():
        raise ValueError("Only regular files can be backed up")
    with source.open("rb") as original:
        with destination.open("xb") as backup:
            try:
                shutil.copyfileobj(original, backup)
                backup.flush()
                os.fsync(backup.fileno())
            except BaseException:
                backup.close()
                destination.unlink()
                raise
    return destination

def stage_file(source, stage, name):
    source, stage = Path(source), Path(stage)
    if not name or Path(name).name != name or name in (".", ".."):
        raise ValueError("Invalid staged filename")
    if source.is_symlink() or not source.is_file():
        raise ValueError("Only regular files can be staged")
    return backup_file(source, stage / name)
