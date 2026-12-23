"""Read-only compatibility hints; never execute or modify a compiler.

An ELF header or adequate CPU count is not evidence of compatibility.
Experimental mode is an explicit opt-in to future isolated tests, not consent
to tune Steam or to share data.
"""
import os
import platform
import stat
from pathlib import Path

def inspect(home=None):
    home = Path.home() if home is None else Path(home)
    candidates = [home / ".local/share/Steam", home / ".steam/steam"]
    roots = []
    for p in candidates:
        if p.is_dir():
            resolved = p.resolve()
            if resolved not in roots:
                roots.append(resolved)
    compiler = "missing"
    if len(roots) > 1:
        compiler = "ambiguous"
    elif roots:
        path = roots[0] / "ubuntu12_64/fossilize_replay"
        try:
            fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
            try:
                info = os.fstat(fd)
                compiler = "unverified_elf" if stat.S_ISREG(info.st_mode) and os.read(fd, 4) == b"\x7fELF" else "unsupported_format"
            finally:
                os.close(fd)
        except OSError:
            compiler = "unavailable"
    try:
        cpus = len(os.sched_getaffinity(0))
    except (AttributeError, OSError):
        cpus = os.cpu_count()
    return {"platform": platform.system(), "architecture": platform.machine(), "available_logical_cpus": cpus,
            "steam_layout": "ambiguous" if len(roots) > 1 else "native_hint" if roots else "missing",
            "compiler": compiler, "compatibility": "unverified", "live_optimizations": []}

def plan(report, *, experimental=False, share_diagnostics=False):
    # These flags are deliberately independent; no networking exists here.
    return {"mode": "experimental_rehearsal" if experimental else "safe",
            "diagnostics_opt_in": bool(share_diagnostics),
            "live_optimizations": [], "preserve_steam_defaults": True,
            "isolated_validation_required": bool(experimental),
            "compatibility": report.get("compatibility", "unverified")}
