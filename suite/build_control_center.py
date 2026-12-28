"""Build an independent, non-executing Aurora Control Center preview ZIP."""
from pathlib import Path
import argparse
import hashlib
import zipfile
ROOT = Path(__file__).resolve().parent / "control_center"
MEMBERS = ("LICENSE", "README.md", "main.py", "plugin.json", "package.json", "dist/index.js", "home-center.js", "home_bridge.py", "user_controls.py", "user-bridge.mjs", "install-user-bridge.sh", "gaming-sleep.mjs")

def build(output):
    with zipfile.ZipFile(output, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name in MEMBERS:
            path = ROOT / name
            if not path.is_file() or path.is_symlink():
                raise ValueError("Invalid plugin source")
            info = zipfile.ZipInfo("AuroraControlCenter/" + name, date_time=(2026, 12, 24, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, path.read_bytes())
    with zipfile.ZipFile(output) as archive:
        if archive.testzip() or sorted(archive.namelist()) != sorted("AuroraControlCenter/" + n for n in MEMBERS):
            raise ValueError("Broken archive")
    return hashlib.sha256(Path(output).read_bytes()).hexdigest()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    print(build(parser.parse_args().output))
