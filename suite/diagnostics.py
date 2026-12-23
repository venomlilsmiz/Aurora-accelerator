"""Local-only diagnostic preview. No transmission, no private paths."""
import json

ENUMS = {
    "platform": {"Linux", "Windows", "Darwin"},
    "architecture": {"x86_64", "aarch64", "AMD64", "arm64", "i386", "i686"},
    "steam_layout": {"native_hint", "ambiguous", "missing"},
    "compiler": {"missing", "ambiguous", "unverified_elf", "unsupported_format", "unavailable"},
    "compatibility": {"unverified", "verified", "failed"},
}
def preview(report):
    clean = {}
    for key, allowed in ENUMS.items():
        value = report.get(key)
        clean[key] = value if isinstance(value, str) and value in allowed else "unknown"
    cpus = report.get("available_logical_cpus")
    clean["available_logical_cpus"] = cpus if type(cpus) is int and 0 < cpus <= 4096 else None
    return {"schema": 1, "capabilities": clean, "transmission": "disabled"}

def consent_preview(report, *, consent=False):
    return {"consent": bool(consent), "preview": preview(report), "uploaded": False}

def preview_text(report):
    return json.dumps(preview(report), indent=2, sort_keys=True)
