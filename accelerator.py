#!/usr/bin/env python3
"""Aurora Accelerator technical preview. Native, per-user Steam on Linux only."""
import argparse
import base64
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import tempfile

VERSION = "0.1.0-alpha.1"
SUPPORTED = "5c5ec667c526bda3ec4cebd4c9db3a0559f7d10620f18174d51a1aa0db561805"
WRAPPER = (Path(__file__).resolve().parent / "fossilize-wrapper").read_bytes()
KEY = b"unShaderBackgroundProcessingThreads"
LINE = re.compile(rb"(?m)^[ \t]*" + KEY + rb"[ \t]+([0-9]+)[ \t]*\r?$")

def sha(data):
    return hashlib.sha256(data).hexdigest()

def regular(path):
    if path.is_symlink() or not path.is_file():
        raise RuntimeError(f"Expected a regular, non-symlink file: {path}")
    if path.stat().st_uid != os.getuid():
        raise RuntimeError(f"File is not owned by the current user: {path}")
    return path.read_bytes()

def atomic(path, data, mode=0o600):
    fd, name = tempfile.mkstemp(prefix="."+path.name+".", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fchmod(f.fileno(), mode)
            os.fsync(f.fileno())
        os.replace(name, path)
        directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        if os.path.exists(name):
            os.unlink(name)

def steam_busy():
    """Best effort guard. User must also fully exit Steam before any changes."""
    for file in Path("/proc").glob("[0-9]*/comm"):
        try:
            if file.stat().st_uid != os.getuid():
                continue
            if file.read_text().strip() in {
                "steam", "steamwebhelper", "fossilize_repla", "fossilize_replay",
                "steam-runtime-l", "steam-runtime-s",
            }:
                return True
        except OSError:
            pass
    return False

def read_optional(path):
    if not path.exists() and not path.is_symlink():
        return None
    return regular(path)

def config_tune(before):
    data = before or b""
    matches = list(LINE.finditer(data))
    # Refuse ambiguous directives, including malformed or duplicate settings.
    candidates = re.findall(rb"(?m)^[ \t]*"+KEY+rb"(?:[ \t]|$)", data)
    if len(candidates) != len(matches) or len(matches) > 1:
        raise RuntimeError("Ambiguous Steam worker setting; no changes made.")
    if matches:
        m = matches[0]
        return data[:m.start(1)] + b"8" + data[m.end(1):]
    sep = b"" if not data or data.endswith(b"\n") else b"\n"
    return data + sep + KEY + b" 8\n"

def encode(data):
    return None if data is None else base64.b64encode(data).decode("ascii")

def decode(data):
    return None if data is None else base64.b64decode(data, validate=True)

class Accelerator:
    def __init__(self, home, steam, supported=SUPPORTED, busy=steam_busy, cpus=None):
        self.home = home
        self.steam = steam.resolve()
        self.root = home / ".local/share/aurora-accelerator-preview"
        self.binary = self.steam / "ubuntu12_64/fossilize_replay"
        self.original = self.binary.with_name("fossilize_replay.aurora-preview-original")
        self.config = self.steam / "steam_dev.cfg"
        self.state = self.root / "state.json"
        self.marker = self.root / "enabled"
        self.supported = supported
        self.busy = busy
        self.cpus = cpus if cpus is not None else len(os.sched_getaffinity(0))

    def init_root(self):
        if os.geteuid() == 0:
            raise RuntimeError("Do not run with sudo/root.")
        self.root.mkdir(parents=True, exist_ok=True, mode=0o700)
        if self.root.is_symlink() or self.root.stat().st_uid != os.getuid():
            raise RuntimeError("Unsafe state directory.")
        if self.root.stat().st_mode & 0o077:
            raise RuntimeError("State directory must be private (chmod 700).")

    def quiet(self):
        if self.busy():
            raise RuntimeError("Fully exit Steam and wait for shader processing to stop first.")

    def state_data(self):
        s = json.loads(regular(self.state))
        if s.get("version") != VERSION or s.get("original_sha256") != self.supported or s.get("steam") != str(self.steam):
            raise RuntimeError("State does not match this release or Steam location.")
        if not isinstance(s.get("workers"), bool):
            raise RuntimeError("Invalid state.")
        return s

    def check_original(self):
        before = regular(self.original)
        if not before.startswith(b"\x7fELF") or sha(before) != self.supported:
            raise RuntimeError("Original compiler backup failed integrity check.")
        return before

    def installed(self):
        return read_optional(self.binary) == WRAPPER

    def validate(self):
        if not self.installed():
            raise RuntimeError("Steam compiler differs from the installed wrapper. It may have been updated.")
        self.check_original()
        return self.state_data()

    def status(self):
        live = read_optional(self.binary)
        active = live == WRAPPER
        backup = read_optional(self.original)
        try:
            last = regular(self.root / "last-launch.tsv").decode().strip().split("\t")
            last_launch = dict(zip(("time", "appid", "timeout_seconds"), last)) if len(last) == 3 else None
        except (OSError, RuntimeError, UnicodeError):
            last_launch = None
        return {
            "last_tuned_launch": last_launch,
            "version": VERSION, "installed": active,
            "enabled": active and self.marker.is_file(),
            "supported_stock_binary": live is not None and sha(live) == self.supported,
            "original_backup_verified": backup is not None and sha(backup) == self.supported,
            "steam_running": self.busy(),
            "scope": "Deadlock (1422450), native Linux Steam ubuntu12_64",
            "logical_cpus_available": self.cpus,
            "state_present": self.state.is_file(),
        }

    def install(self, workers=False):
        self.quiet()
        if self.state.exists() or self.original.exists() or self.marker.exists():
            raise RuntimeError("An installation or recovery state already exists. Use status/restore.")
        live = regular(self.binary)
        if not live.startswith(b"\x7fELF") or sha(live) != self.supported:
            raise RuntimeError("Unsupported Steam compiler. No compiler or config changed. Do not bypass this check.")
        if workers and self.cpus < 8:
            raise RuntimeError("The 8-worker preview requires at least 8 available logical CPUs.")
        cfg = read_optional(self.config) if workers else None
        tuned = config_tune(cfg) if workers else None
        mode = stat.S_IMODE(self.binary.stat().st_mode)
        config_mode = stat.S_IMODE(self.config.stat().st_mode) if cfg is not None else 0o644
        state = {"version": VERSION, "steam": str(self.steam),
                 "original_sha256": self.supported, "mode": mode, "workers": workers,
                 "previous_config": encode(cfg), "tuned_config": encode(tuned),
                 "config_mode": config_mode}
        atomic(self.state, json.dumps(state, indent=2).encode())
        atomic(self.original, live, mode)
        self.quiet()
        if regular(self.binary) != live:
            raise RuntimeError("Steam compiler changed during preparation. Restore/review state.")
        atomic(self.binary, WRAPPER, mode)
        try:
            self.enable()
        except Exception:
            # Keep original and state for explicit recovery if any restoration step fails.
            self.marker.unlink(missing_ok=True)
            if self.installed():
                atomic(self.binary, self.check_original(), mode)
            self.restore_config(state)
            raise
        return self.status()

    def enable(self):
        self.quiet()
        s = self.validate()
        if s["workers"]:
            if self.cpus < 8:
                raise RuntimeError("Fewer than eight available logical CPUs.")
            old, new = decode(s["previous_config"]), decode(s["tuned_config"])
            current = read_optional(self.config)
            if current not in (old, new):
                raise RuntimeError("Steam config changed outside Aurora; refusing to overwrite it.")
            if current != new:
                atomic(self.config, new, s["config_mode"])
        atomic(self.marker, b"1\n")
        return self.status()

    def restore_config(self, s):
        if not s["workers"]:
            return None
        old, new = decode(s["previous_config"]), decode(s["tuned_config"])
        current = read_optional(self.config)
        if current == old:
            return None
        if current != new:
            return "Steam config changed independently; left untouched. Review unShaderBackgroundProcessingThreads manually."
        if old is None:
            self.config.unlink()
        else:
            atomic(self.config, old, s["config_mode"])
        return None

    def disable(self):
        self.quiet()
        s = self.state_data()
        self.marker.unlink(missing_ok=True)
        warning = self.restore_config(s)
        return {**self.status(), "warning": warning}

    def restore(self):
        self.quiet()
        s = self.state_data()
        self.marker.unlink(missing_ok=True)
        warning = self.restore_config(s)
        current = read_optional(self.binary)
        if current == WRAPPER:
            atomic(self.binary, self.check_original(), s["mode"])
        elif current is None:
            raise RuntimeError("Steam compiler is missing. Use Steam repair; original backup retained.")
        elif sha(current) != self.supported:
            update = "Compiler updated or modified independently; left untouched."
            warning = f"{warning} {update}" if warning else update
        result = {**self.status(), "warning": warning}
        # Keep recovery data if a conflict needs manual review.
        if warning is None:
            if self.original.exists():
                self.check_original()
                self.original.unlink()
            self.state.unlink()
            result = self.status()
        return result

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("command", choices=("status", "install", "enable", "disable", "restore"))
    p.add_argument("--eight-workers", action="store_true",
                   help="Install only: opt into a global 8-worker background Steam setting.")
    args = p.parse_args()
    if args.eight_workers and args.command != "install":
        p.error("--eight-workers is for install only")
    home = Path.home()
    a = Accelerator(home, home / ".local/share/Steam")
    try:
        a.init_root()
        with (a.root / "control.lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            result = a.install(args.eight_workers) if args.command == "install" else getattr(a, args.command)()
        print(json.dumps(result, indent=2))
        return 2 if result.get("warning") else 0
    except (RuntimeError, OSError, ValueError, KeyError) as e:
        print(json.dumps({"error": str(e)}, indent=2))
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
