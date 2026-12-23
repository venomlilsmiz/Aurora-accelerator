#!/usr/bin/env python3
"""Opt-in native Steam background worker setting. Never writes executables."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import stat
import tempfile

from compiler_probe import find_compiler
from safety import private_dir, regular_fd, writer_lock

KNOWN = "5c5ec667c526bda3ec4cebd4c9db3a0559f7d10620f18174d51a1aa0db561805"
KEY = b"unShaderBackgroundProcessingThreads"
DIRECTIVE = re.compile(rb"(?mi)^[ \t]*"+KEY+rb"(?=[ \t=\r\n]|$)")
MAX_CONFIG = 1024 * 1024


def read_config(path, limit=MAX_CONFIG):
    try:
        with os.fdopen(regular_fd(path), "rb") as stream:
            st = os.fstat(stream.fileno())
            data = stream.read(limit+1)
            if len(data)>limit or st.st_mode & 0o022:
                raise ValueError("Unsafe file size or permissions")
            return data, stat.S_IMODE(st.st_mode)
    except FileNotFoundError:
        return None, 0o600


def steam_busy():
    for p in Path("/proc").glob("[0-9]*/comm"):
        try:
            if p.stat().st_uid != os.getuid():
                continue
            name = p.read_text().strip().lower()
            if name.startswith(("steam","fossilize","pressure-vessel","pv-bwrap","proton","wine")):
                return True
        except (OSError, UnicodeError):
            continue
    return False


def amended(data, workers):
    data = data or b""
    if DIRECTIVE.search(data):
        raise ValueError("Existing worker directive; leave it to its current owner")
    if b"\0" in data:
        raise ValueError("Unsupported configuration")
    end = b"\r\n" if b"\r\n" in data else b"\n"
    return data + (end if data and not data.endswith(b"\n") else b"") + KEY + b" " + str(workers).encode() + end


def sync_dir(path):
    fd = os.open(path, os.O_DIRECTORY | os.O_RDONLY | os.O_NOFOLLOW)
    try: os.fsync(fd)
    finally: os.close(fd)


def publish(path, data, mode=0o600):
    fd,tmp = tempfile.mkstemp(prefix=".aurora-worker-",dir=path.parent)
    try:
        with os.fdopen(fd,"wb") as stream:
            os.fchmod(stream.fileno(),mode)
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp,path)
        sync_dir(path.parent)
    finally:
        if os.path.lexists(tmp): os.unlink(tmp)


def encode(value):
    return None if value is None else base64.b64encode(value).decode("ascii")


def decode(value):
    return None if value is None else base64.b64decode(value,validate=True)


class WorkerControl:
    def __init__(self, home=None, *, busy=steam_busy, fingerprint=KNOWN, cpus=None):
        self.home = Path.home() if home is None else Path(home)
        self.root = self.home/".local/share/aurora-worker-only"
        self.state = self.root/"receipt.json"
        self.busy = busy
        self.fingerprint = fingerprint
        self.cpus = len(os.sched_getaffinity(0)) if cpus is None else cpus

    def paths(self):
        binary = find_compiler(self.home)
        if binary is None:
            raise ValueError("Native Steam installation missing or ambiguous")
        if not binary.is_relative_to(self.home.resolve()):
            raise ValueError("Steam must be in the user's home")
        return binary, binary.parent.parent/"steam_dev.cfg"

    def receipt(self):
        if not self.root.exists() and not self.root.is_symlink():
            return None
        fd = private_dir(self.root)
        os.close(fd)
        raw,_ = read_config(self.state,4*MAX_CONFIG)
        if raw is None: return None
        r = json.loads(raw)
        if set(r) != {"version","steam","before","after","mode","workers"} or r["version"] != 1:
            raise ValueError("Invalid recovery receipt")
        if type(r["mode"]) is not int or r["mode"] & ~0o755 or type(r["workers"]) is not int or not 2 <= r["workers"] <= 8:
            raise ValueError("Invalid recovery fields")
        if decode(r["after"]) != amended(decode(r["before"]),r["workers"]):
            raise ValueError("Recovery content is inconsistent")
        return r

    def status(self):
        binary,cfg = self.paths()
        data,_ = read_config(cfg)
        r = self.receipt()
        if r is not None and r["steam"] != str(cfg):
            raise ValueError("Steam location changed; manual review required")
        state = "unmanaged" if data and DIRECTIVE.search(data) else "stock"
        if r is not None:
            state = "enabled" if data==decode(r["after"]) else "disabled" if data==decode(r["before"]) else "review_required"
        return {"mode":"worker-only","state":state,"workers":r["workers"] if r else None,
                "steam_running":self.busy(),"compiler_changed_by_aurora":False}

    def quiet(self):
        if self.busy():
            raise ValueError("Fully exit Steam and shader jobs before changes")

    def action(self, action, workers=8, *, confirmed=False):
        if not confirmed or platform.system()!="Linux" or os.geteuid()==0:
            raise ValueError("Explicit confirmation and a non-root Linux account required")
        if action not in ("enable","disable"): raise ValueError("Invalid action")
        if action=="enable" and (type(workers) is not int or not 2 <= workers <= min(8,self.cpus)):
            raise ValueError("Worker count exceeds the conservative CPU limit")
        binary,cfg = self.paths()
        self.quiet()
        # Creation is limited to this private receipt directory, not Steam.
        self.root.mkdir(mode=0o700,parents=True,exist_ok=True)
        fd = private_dir(self.root)
        try:
            with writer_lock(fd):
                r = self.receipt()
                before, mode = read_config(cfg)
                if r is None:
                    if action=="disable": return self.status()
                    # For now only the verified stock build may opt in. Unknown stays stock.
                    raw,_ = read_config(binary,128*1024**2)
                    if raw is None or not raw.startswith(b"\x7fELF") or hashlib.sha256(raw).hexdigest()!=self.fingerprint:
                        raise ValueError("Stock compiler not validated; no Steam change")
                    after = amended(before,workers)
                    r = {"version":1,"steam":str(cfg),"before":encode(before),"after":encode(after),"mode":mode,"workers":workers}
                    publish(self.state,json.dumps(r,sort_keys=True).encode())
                if r["steam"]!=str(cfg): raise ValueError("Steam location changed")
                old,new = decode(r["before"]),decode(r["after"])
                if before not in (old,new) or (before is not None and mode!=r["mode"]):
                    raise ValueError("Configuration changed outside Aurora; manual review required")
                if action=="enable":
                    raw,_ = read_config(binary,128*1024**2)
                    if raw is None or not raw.startswith(b"\x7fELF") or hashlib.sha256(raw).hexdigest()!=self.fingerprint:
                        raise ValueError("Stock compiler not validated; no Steam change")
                    if workers!=r["workers"]: raise ValueError("Existing receipt uses a different worker count")
                desired = new if action=="enable" else old
                self.quiet()
                if read_config(cfg)!=(before,mode): raise ValueError("Configuration changed during review")
                if desired!=before:
                    if desired is None:
                        cfg.unlink()
                        sync_dir(cfg.parent)
                    else:
                        publish(cfg,desired,r["mode"])
                return self.status()
        finally: os.close(fd)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=("status","enable","disable"))
    p.add_argument("--workers",type=int,default=8)
    p.add_argument("--confirm",action="store_true")
    args=p.parse_args()
    try:
        c=WorkerControl()
        print(json.dumps(c.status() if args.action=="status" else c.action(args.action,args.workers,confirmed=args.confirm),indent=2))
    except (OSError,ValueError,RuntimeError) as error:
        p.exit(1,str(error)+"\n")

if __name__=="__main__": main()
