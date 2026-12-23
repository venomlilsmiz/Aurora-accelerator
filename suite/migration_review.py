"""Read-only review of an existing Orbit or Glass installation.

No adoption, execution, activation or remote diagnostic transmission. An
identical package file is not evidence of ownership.
"""
from pathlib import Path
import hashlib
import os
import stat

from workspace import ROOT, read_package

LEGACY = {"Orbit": "homebrew/plugins/AuroraOrbit",
          "Glass": "homebrew/themes/Aurora Glass"}
MAX_FILES = 4096
MAX_BYTES = 16 * 1024 ** 2


def review(component, home=None, directory=ROOT / "packages"):
    if component not in LEGACY:
        raise ValueError("Only Orbit and Glass support migration review")
    home = Path.home() if home is None else Path(home)
    target = home / LEGACY[component]
    _, files = read_package(component, directory)
    counts = dict(identical=0, changed=0, missing=0, extra=0, unsafe=0)
    # No traversal through symbolic links, even in parent directories.
    for i, part in enumerate(Path(LEGACY[component]).parts):
        ancestor = home.joinpath(*Path(LEGACY[component]).parts[:i+1])
        try:
            mode = ancestor.lstat().st_mode
        except FileNotFoundError:
            return {"state": "not_installed", **counts}
        if not stat.S_ISDIR(mode):
            return {"state": "manual_review", **dict(counts, unsafe=1)}
    remaining = set(files)
    budget = MAX_FILES
    def fail(error):
        raise error
    for root, dirs, names in os.walk(target, followlinks=False, onerror=fail):
        root = Path(root)
        budget -= len(dirs) + len(names)
        if budget < 0:
            return {"state": "manual_review", **dict(counts, unsafe=counts["unsafe"]+1)}
        for name in dirs[:]:
            if not stat.S_ISDIR((root/name).lstat().st_mode):
                counts["unsafe"] += 1
                dirs.remove(name)
        for name in names:
            path = root/name
            rel = path.relative_to(target).as_posix()
            expected = files.get(rel)
            remaining.discard(rel)
            info = path.lstat()
            if not stat.S_ISREG(info.st_mode):
                counts["unsafe"] += 1
            elif expected is None:
                counts["extra"] += 1
            elif info.st_size != len(expected):
                counts["changed"] += 1
            elif info.st_size > MAX_BYTES:
                counts["unsafe"] += 1
            else:
                fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
                with os.fdopen(fd,"rb") as stream:
                    before = os.fstat(stream.fileno())
                    if not stat.S_ISREG(before.st_mode) or (before.st_dev,before.st_ino) != (info.st_dev,info.st_ino) or before.st_size != info.st_size:
                        counts["unsafe"] += 1
                        continue
                    data = stream.read(len(expected)+1)
                    after = os.fstat(stream.fileno())
                if (after.st_size,after.st_mtime_ns,after.st_ctime_ns) != (before.st_size,before.st_mtime_ns,before.st_ctime_ns):
                    counts["unsafe"] += 1
                else:
                    counts["identical" if hashlib.sha256(data).digest()==hashlib.sha256(expected).digest() else "changed"] += 1
    counts["missing"] = len(remaining)
    return {"state": "preserve_existing", **counts}
