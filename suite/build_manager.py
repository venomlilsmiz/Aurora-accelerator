"""Build a reproducible manager preview archive; no release or live install."""
from pathlib import Path
import argparse
import hashlib
import zipfile
import package
from workspace import PACKAGES, read_package

ROOT = Path(__file__).resolve().parent
FILES = ("manager.py", "preflight.py", "capabilities.py", "diagnostics.py", "compiler_probe.py", "worker_control.py", "WORKER-ONLY.md",
         "workspace.py", "target_install.py", "managed_live.py", "install_flow.py", "migration_review.py", "safety.py", "journal.py",
         "package.py", "launch-manager.sh", "README.md", "LICENSE")
def build(output):
    output = Path(output)
    # Never overwrite an existing archive.
    for name in PACKAGES:
        read_package(name)
    entries = [(name, ROOT / name) for name in FILES]
    entries += [("packages/" + item[0], ROOT / "packages" / item[0]) for item in PACKAGES.values()]
    entries += [("packages/SHA256SUMS.txt", ROOT / "packages/SHA256SUMS.txt")]
    # Preserve the preflight source hints in the portable package.
    entries += [("orbit/plugin.json", ROOT / "orbit/plugin.json"), ("glass/theme.json", ROOT / "glass/theme.json")]
    with zipfile.ZipFile(output, "x", compression=zipfile.ZIP_DEFLATED) as z:
        for name, path in sorted(entries):
            if path.is_symlink() or not path.is_file():
                raise ValueError("Unsafe preview source")
            info = zipfile.ZipInfo("Aurora Manager/" + name, date_time=(2026,12,23,0,0,0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = ((0o100755 if name.endswith(".sh") else 0o100644) << 16)
            z.writestr(info, path.read_bytes())
    with zipfile.ZipFile(output) as z:
        if z.testzip() is not None:
            raise ValueError("Archive validation failed")
    return hashlib.sha256(output.read_bytes()).hexdigest()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    print(build(parser.parse_args().output))
