"""Explicit, user-owned live package placement. Never activates a plugin or Steam tuning.

Existing unowned targets are refused. Originals are moved to a private backup
area outside loader-scanned directories, never deleted. Interrupted operations
stop further writes until manually reviewed.
"""
import argparse
import json
import os
import tempfile
import uuid
from pathlib import Path
from target_install import TargetRehearsal, write_exclusive, json_bytes, read_json, sync_dir, nonce_ok
from safety import private_dir, writer_lock
from workspace import ROOT, PACKAGES, read_package, hash_bytes, select
from journal import valid_digest
import ctypes

TARGETS = {"Accelerator": ".local/share/aurora-suite/Accelerator",
           "Orbit": "homebrew/plugins/AuroraOrbit",
           "Glass": "homebrew/themes/Aurora Glass Managed"}
SAFE_ACCEL_FILES = ("compiler_probe.py", "safety.py", "diagnostics.py", "capabilities.py", "LICENSE")
STATE = "live-registry.json"
PENDING = "live-pending.json"

def check_parent(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        info = os.fstat(fd)
        if info.st_uid not in (os.getuid(), 0) or info.st_mode & 0o022:
            raise ValueError("Unsafe target directory")
        if not os.access(path, os.W_OK | os.X_OK):
            raise PermissionError("Target is not user-writable; use the supported loader installation workflow")
    finally:
        os.close(fd)

def rename_between(source, target):
    sfd = os.open(source.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    dfd = os.open(target.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        libc = ctypes.CDLL(None, use_errno=True)
        fn = getattr(libc, "renameat2", None)
        if fn is None: raise RuntimeError("Atomic no-replace rename unavailable")
        fn.argtypes = (ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint)
        if fn(sfd, os.fsencode(source.name), dfd, os.fsencode(target.name), 1):
            code = ctypes.get_errno()
            raise OSError(code, os.strerror(code))
        os.fsync(dfd); os.fsync(sfd)
    finally:
        os.close(dfd); os.close(sfd)

def payload(name, directory=ROOT / "packages"):
    if name == "Accelerator":
        # Do not distribute or execute legacy compiler wrappers through this path.
        files = {n:(ROOT/n).read_bytes() for n in SAFE_ACCEL_FILES}
        files["README.md"] = b"Aurora Accelerator safe tools. Run compiler_probe.py --experimental for an isolated interface check. No worker setting or Steam executable is changed.\n"
        digest = hash_bytes(json_bytes({k:hash_bytes(v) for k,v in files.items()}))
        return digest, files
    version, files = read_package(name, directory)
    if name == "Glass":
        theme = json.loads(files["theme.json"])
        theme["name"] = "Aurora Glass Managed"
        files["theme.json"] = json_bytes(theme)
        version = hash_bytes(json_bytes({k:hash_bytes(v) for k,v in files.items()}))
    return version, files

class LiveInstaller:
    def __init__(self, home=None):
        self.home = Path.home().resolve() if home is None else Path(home).resolve(strict=True)
        self.root = self.home / ".local/share/aurora-suite-manager"
        # No live state initialization until the user actually invokes an action.

    def _initialize(self):
        current = self.home
        for part in (".local", "share", "aurora-suite-manager"):
            current /= part
            current.mkdir(mode=0o700, exist_ok=True)
            check_parent(current)
        fd = private_dir(self.root)
        os.close(fd)

    def _target(self, name):
        target = self.home / TARGETS[name]
        current = self.home
        for part in Path(TARGETS[name]).parts[:-1]:
            current /= part
            # Only the private Accelerator destination may create missing parents.
            if name == "Accelerator":
                current.mkdir(mode=0o700, exist_ok=True)
            check_parent(current)
        return target

    def _state(self):
        try: state = read_json(self.root / STATE)
        except FileNotFoundError: return {"schema": 1, "components": {}}
        if not isinstance(state, dict) or set(state) != {"schema", "components"} or state["schema"] != 1 or not isinstance(state["components"], dict) or set(state["components"]) - TARGETS.keys():
            raise ValueError("Invalid live ownership registry")
        for item in state["components"].values():
            if not isinstance(item, dict) or set(item) != {"nonce", "package_sha256", "files", "device", "inode"} or not nonce_ok(item["nonce"]) or any(type(item[k]) is not int or item[k]<0 for k in ("device","inode")) or not valid_digest(item["package_sha256"]) or not isinstance(item["files"], dict) or not all(valid_digest(v) for v in item["files"].values()):
                raise ValueError("Invalid live ownership record")
            for k in item["files"]:
                if not isinstance(k,str) or not k or Path(k).is_absolute() or any(part in (".","..","") for part in k.split("/")):
                    raise ValueError("Unsafe owned path")
        return state

    def _publish(self, state):
        fd,name=tempfile.mkstemp(prefix=".live-registry-",dir=self.root)
        with os.fdopen(fd,"wb") as stream:
            stream.write(json_bytes(state));stream.flush();os.fsync(stream.fileno())
        os.replace(name,self.root/STATE);sync_dir(self.root)

    def action(self, action, names, *, confirmed=False, directory=ROOT/"packages"):
        if not confirmed: raise ValueError("Explicit live file placement confirmation required")
        if action not in ("install","update","remove"): raise ValueError("Unknown action")
        names=select(names)
        self._initialize()
        fd=private_dir(self.root)
        try:
            with writer_lock(fd):
                if os.path.lexists(self.root/PENDING):raise RuntimeError("Interrupted live operation requires manual review")
                state=self._state();prepared=[]
                helper=TargetRehearsal(self.root)
                # Stage outside Decky/CSS Loader scanned directories.
                for name in names:
                    target=self._target(name);old=state["components"].get(name)
                    if old: helper._verify(target,old)
                    elif os.path.lexists(target):raise FileExistsError("Unmanaged target exists: "+name)
                    if action=="update" and not old:raise ValueError("Component is not managed: "+name)
                    if action=="remove":
                        if old:prepared.append((name,target,old,None,None))
                        continue
                    version,files=payload(name,directory)
                    if old and old["package_sha256"]==version:continue
                    if old and action=="install":raise ValueError("Use Update for "+name)
                    prepared.append((name,target,old,version,files))
                for name,target,old,version,files in prepared:
                    stage,new=helper._stage(self.root/"placeholder",version,files) if files is not None else (None,None)
                    backup=self.root/("backup-"+name+"-"+uuid.uuid4().hex) if old else None
                    write_exclusive(self.root/PENDING,json_bytes({"component":name,"action":action,"old":old,"new":new,"stage":stage.name if stage else None,"backup":backup.name if backup else None}))
                    sync_dir(self.root)
                    if old:
                        helper._verify(target,old);rename_between(target,backup)
                    if stage:
                        rename_between(stage,target);helper._verify(target,new)
                    if new:state["components"][name]=new
                    else:state["components"].pop(name)
                    self._publish(state)
                    (self.root/PENDING).unlink();sync_dir(self.root)
                return state
        finally:os.close(fd)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=("install","update","remove"))
    parser.add_argument("components",nargs="+",choices=tuple(TARGETS))
    parser.add_argument("--confirm-live",action="store_true")
    args=parser.parse_args()
    try: print(json.dumps(LiveInstaller().action(args.action,args.components,confirmed=args.confirm_live),indent=2))
    except (OSError,ValueError,RuntimeError) as error: parser.exit(1,str(error)+"\n")
