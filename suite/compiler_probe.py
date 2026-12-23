"""Explicit opt-in, sandboxed compiler-interface probe. Never tunes Steam."""
import argparse
import hashlib
import json
import os
import re
import resource
import signal
import subprocess
import tempfile
from pathlib import Path
from safety import regular_fd

BWRAP = "/usr/bin/bwrap"
MAX_BINARY = 128 * 1024 * 1024
MAX_OUTPUT = 1024 * 1024

def find_compiler(home):
    roots = {p.resolve() for p in (home / ".local/share/Steam", home / ".steam/steam") if p.is_dir()}
    if len(roots) != 1:
        return None
    return next(iter(roots)) / "ubuntu12_64/fossilize_replay"

def sandbox_command(directory):
    # No host home, Steam caches, GPU, or network. No unconfined fallback.
    return [BWRAP, "--unshare-all", "--die-with-parent", "--new-session",
            "--clearenv", "--ro-bind", "/usr", "/usr",
            "--symlink", "usr/lib64", "/lib64", "--symlink", "usr/lib", "/lib",
            "--symlink", "usr/bin", "/bin", "--proc", "/proc", "--dev", "/dev",
            "--tmpfs", "/tmp", "--dir", "/home", "--dir", "/home/probe",
            "--ro-bind", str(directory), "/probe", "--setenv", "HOME", "/home/probe",
            "--setenv", "PATH", "/usr/bin", "--chdir", "/tmp",
            "/probe/fossilize_replay", "--help"]

def limits():
    resource.setrlimit(resource.RLIMIT_FSIZE, (MAX_OUTPUT, MAX_OUTPUT))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    resource.setrlimit(resource.RLIMIT_CPU, (8, 8))

def run_sandbox(command, output):
    with output.open("xb") as stream:
        proc = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT,
                                stdin=subprocess.DEVNULL, env={"PATH": "/usr/bin"},
                                start_new_session=True, preexec_fn=limits)
        try:
            return proc.wait(timeout=12)
        except subprocess.TimeoutExpired:
            try: os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError: pass
            proc.wait()
            return -1

def probe(home=None, *, experimental=False):
    base = {"mode": "safe", "interface": "unverified", "worker_option": False,
            "timeout_option": False, "live_optimizations": [], "performance_verified": False}
    if not experimental:
        return base
    base["mode"] = "experimental"
    if not Path(BWRAP).is_file() or not os.access(BWRAP, os.X_OK):
        return {**base, "interface": "sandbox_unavailable"}
    compiler = find_compiler(Path.home() if home is None else Path(home))
    if compiler is None:
        return {**base, "interface": "missing_or_ambiguous"}
    try:
        with os.fdopen(regular_fd(compiler), "rb") as source:
            if os.fstat(source.fileno()).st_size > MAX_BINARY:
                return {**base, "interface": "unsupported_format"}
            data = source.read(MAX_BINARY + 1)
        if not data.startswith(b"\x7fELF") or len(data) > MAX_BINARY:
            return {**base, "interface": "unsupported_format"}
        # Neither the binary fingerprint nor the raw help output leaves this function.
        with tempfile.TemporaryDirectory(prefix="aurora-compiler-probe-") as tmp:
            directory = Path(tmp)
            copy = directory / "fossilize_replay"
            copy.write_bytes(data)
            copy.chmod(0o500)
            if hashlib.sha256(copy.read_bytes()).digest() != hashlib.sha256(data).digest():
                return {**base, "interface": "copy_failed"}
            output = directory / "output.txt"
            result = run_sandbox(sandbox_command(directory), output)
            if result != 0:
                return {**base, "interface": "sandbox_or_probe_failed"}
            with output.open("rb") as stream:
                help_text = stream.read(MAX_OUTPUT).decode("utf-8", errors="replace")
            workers = bool(re.search(r"(?<![\w-])--num-threads(?![\w-])", help_text))
            timeout = bool(re.search(r"(?<![\w-])--timeout-seconds(?![\w-])", help_text))
            return {**base, "interface": "options_detected" if workers or timeout else "options_missing",
                    "worker_option": workers, "timeout_option": timeout}
    except (OSError, ValueError, subprocess.SubprocessError):
        return {**base, "interface": "sandbox_or_probe_failed"}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--experimental", action="store_true", help="Consent to a sandboxed --help probe only")
    print(json.dumps(probe(experimental=parser.parse_args().experimental), indent=2))
