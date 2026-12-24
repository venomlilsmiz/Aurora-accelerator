"""Isolated package lifecycle rehearsal, not a live Steam installer.

Each successful action publishes one atomic registry. Old generations and
unpublished staging directories are retained as backups/manual review evidence.
No component programs are run, and no user Steam files are accessed.
"""
import argparse
import hashlib
import json
import os
import re
import tempfile
import zipfile
from pathlib import Path
from safety import private_dir, writer_lock, regular_fd
from journal import valid_digest
import package

ROOT = Path(__file__).resolve().parent
PACKAGES = {
    "Accelerator": ("Aurora-Accelerator-2.1.0-alpha.1.zip", "Aurora Accelerator", package.ACCEL),
    "Orbit": ("Aurora-Orbit-1.1.0-alpha.3.zip", "AuroraOrbit", package.ORBIT),
    "Glass": ("Aurora-Glass-1.1.0-alpha.3.zip", "Aurora Glass", package.GLASS),
}
REGISTRY = "registry.json"
MARKER = ".aurora-isolated-workspace"
MARKER_BYTES = b"Aurora isolated rehearsal v1\n"
GENERATION = re.compile(r"generation-[a-z0-9_]{8}")

def hash_bytes(data):
    return hashlib.sha256(data).hexdigest()

def select(names):
    names = list(names)
    if not names or len(set(names)) != len(names) or set(names) - PACKAGES.keys():
        raise ValueError("Select one or more distinct known components")
    return names

def read_package(component, directory=ROOT / "packages"):
    filename, top, members = PACKAGES[component]
    directory = Path(directory)
    sums = {}
    with os.fdopen(regular_fd(directory / "SHA256SUMS.txt"), "r") as stream:
        for line in stream:
            digest, name = line.rstrip("\n").split("  ", 1)
            if not valid_digest(digest) or name in sums:
                raise ValueError("Invalid package checksum list")
            sums[name] = digest
    with os.fdopen(regular_fd(directory / filename), "rb") as stream:
        data = stream.read()
    version = hash_bytes(data)
    if sums.get(filename) != version:
        raise ValueError("Package checksum mismatch")
    import io
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        infos = z.infolist()
        expected = {top + "/" + name for name in members}
        if len(infos) != len(expected) or {i.filename for i in infos} != expected:
            raise ValueError("Unexpected package members")
        files = {}
        for info in infos:
            if (info.external_attr >> 16) & 0o170000 != 0o100000 or info.file_size > 16 * 1024 * 1024:
                raise ValueError("Unsafe package member")
            files[info.filename[len(top)+1:]] = z.read(info)
    return version, files

class Workspace:
    def __init__(self, directory):
        self.root = Path(directory).absolute()

    @classmethod
    def create(cls, parent):
        # Always allocate a new private directory; never adopt an existing path.
        root = Path(tempfile.mkdtemp(prefix="aurora-rehearsal-", dir=parent))
        fd = private_dir(root)
        try:
            with os.fdopen(regular_fd(MARKER, os.O_WRONLY | os.O_CREAT | os.O_EXCL, dir_fd=fd), "wb") as stream:
                stream.write(MARKER_BYTES)
                stream.flush()
                os.fsync(stream.fileno())
            os.fsync(fd)
        finally:
            os.close(fd)
        return cls(root)

    def _check_marker(self, fd):
        with os.fdopen(regular_fd(MARKER, dir_fd=fd), "rb") as stream:
            if stream.read() != MARKER_BYTES:
                raise ValueError("Not an Aurora rehearsal workspace")

    def _read(self, fd):
        self._check_marker(fd)
        try:
            with os.fdopen(regular_fd(REGISTRY, dir_fd=fd), "r") as stream:
                data = json.load(stream)
        except FileNotFoundError:
            return {"schema": 1, "components": {}}
        if not isinstance(data, dict) or data.get("schema") != 1 or set(data) != {"schema", "components"} or not isinstance(data["components"], dict) or set(data["components"]) - PACKAGES.keys():
            raise ValueError("Invalid workspace registry")
        for name, item in data["components"].items():
            if not isinstance(item, dict) or set(item) != {"package_sha256", "generation", "files"} or not valid_digest(item["package_sha256"]) or not isinstance(item["generation"], str) or not GENERATION.fullmatch(item["generation"]) or not isinstance(item["files"], dict) or set(item["files"]) != set(PACKAGES[name][2]) or not all(valid_digest(v) for v in item["files"].values()):
                raise ValueError("Invalid component record")
        return data

    def _verify(self, item):
        generation = self.root / item["generation"]
        fd = private_dir(generation)
        try:
            for name, expected in item["files"].items():
                relative = Path(name)
                parent = generation
                for part in relative.parts[:-1]:
                    parent /= part
                    child = private_dir(parent)
                    os.close(child)
                with os.fdopen(regular_fd(generation / relative), "rb") as stream:
                    if hash_bytes(stream.read()) != expected:
                        raise ValueError("Managed file changed; manual review required")
        finally:
            os.close(fd)

    def _stage(self, files):
        generation = Path(tempfile.mkdtemp(prefix="generation-", dir=self.root))
        for name, contents in files.items():
            target = generation / name
            target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            with os.fdopen(regular_fd(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL), "wb") as stream:
                stream.write(contents)
                stream.flush()
                os.fsync(stream.fileno())
        for directory, _, _ in os.walk(generation, topdown=False):
            fd = private_dir(directory)
            try: os.fsync(fd)
            finally: os.close(fd)
        return generation.name

    def _publish(self, root_fd, data):
        fd, name = tempfile.mkstemp(prefix=".registry-", dir=self.root)
        temp = Path(name)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as stream:
                json.dump(data, stream, indent=2, sort_keys=True)
                stream.flush()
                os.fsync(stream.fileno())
            os.fsync(root_fd)
            os.replace(temp.name, REGISTRY, src_dir_fd=root_fd, dst_dir_fd=root_fd)
            os.fsync(root_fd)
        finally:
            temp.unlink(missing_ok=True)

    def status(self):
        fd = private_dir(self.root)
        try:
            self._check_marker(fd)
            with writer_lock(fd):
                data = self._read(fd)
                for item in data["components"].values():
                    self._verify(item)
                return data
        finally:
            os.close(fd)

    def action(self, action, names, directory=ROOT / "packages"):
        names = select(names)
        if action not in ("install", "update", "remove"):
            raise ValueError("Unknown action")
        fd = private_dir(self.root)
        try:
            self._check_marker(fd)
            with writer_lock(fd):
                data = self._read(fd)
                components = data["components"]
                # Verify selected existing generations before altering the active registry.
                for name in names:
                    if name in components:
                        self._verify(components[name])
                    if action == "update" and name not in components:
                        raise ValueError("Cannot update an uninstalled component")
                if action == "remove":
                    for name in names:
                        components.pop(name, None)
                else:
                    for name in names:
                        version, files = read_package(name, directory)
                        previous = components.get(name)
                        if previous and previous["package_sha256"] == version:
                            continue
                        if previous and action == "install":
                            raise ValueError("Component already installed; choose Update")
                        generation = self._stage(files)
                        components[name] = {"package_sha256": version, "generation": generation,
                                            "files": {k: hash_bytes(v) for k, v in files.items()}}
                self._publish(fd, data)
                return data
        finally:
            os.close(fd)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, required=True, help="Existing private test directory; never a Steam directory")
    parser.add_argument("action", choices=["create", "status", "install", "update", "remove"])
    parser.add_argument("components", nargs="*", choices=list(PACKAGES), default=None)
    args = parser.parse_args()
    if args.action == "create":
        print(Workspace.create(args.workspace).root)
        return
    workspace = Workspace(args.workspace)
    print(json.dumps(workspace.status() if args.action == "status" else workspace.action(args.action, args.components), indent=2))

if __name__ == "__main__":
    main()
