"""Read-only component preflight for Aurora Suite Manager."""
from pathlib import Path
import json
import platform
import shutil
import zipfile
from capabilities import inspect
from workspace import PACKAGES, read_package

ROOT = Path(__file__).resolve().parent
SOURCES = {
    "Accelerator": ROOT / "packages" / PACKAGES["Accelerator"][0],
    "Orbit": ROOT / "orbit" / "plugin.json",
    "Glass": ROOT / "glass" / "theme.json",
}

def preflight(selected, home=None):
    unknown = set(selected) - SOURCES.keys()
    if unknown:
        raise ValueError("Unknown component")
    home = Path.home() if home is None else Path(home)
    linux = platform.system() == "Linux"
    steam = any(p.is_dir() for p in (home / ".steam/steam", home / ".local/share/Steam"))
    plugins = home / "homebrew/plugins"
    themes = home / "homebrew/themes"
    result = {}
    for name in SOURCES:
        if name not in selected:
            continue
        try:
            read_package(name)
            package_valid = True
        except (OSError, ValueError, RuntimeError, zipfile.BadZipFile):
            package_valid = False
        checks = {"linux": linux, "source_present": SOURCES[name].is_file(), "package_verified": package_valid, "native_steam_hint": steam}
        if name == "Orbit":
            checks["decky_directory_hint"] = plugins.is_dir()
        elif name == "Glass":
            checks["css_loader_directory_hint"] = themes.is_dir()
        else:
            checks["python_available"] = shutil.which("python3") is not None
        result[name] = {"checks": checks, "status": "unverified" if all(checks.values()) else "needs_review"}
        if name == "Accelerator":
            result[name]["capabilities"] = inspect(home)
    return result

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("components", nargs="+", choices=list(SOURCES))
    args = parser.parse_args()
    print(json.dumps(preflight(args.components), indent=2))
