#!/usr/bin/env python3
"""Build independent, non-executing ZIP packages from reviewed source files."""
from pathlib import Path
import zipfile, hashlib, json, sys
ROOT=Path(__file__).resolve().parent
ENGINE=ROOT.parent
OUTPUT=ROOT/"packages"
def files(root, top, allowed):
    for name in allowed:
        p=root/name
        if not p.is_file() or p.is_symlink():raise RuntimeError(f"Missing/unsafe source: {p}")
        yield f"{top}/{name}",p
ORBIT=("LICENSE","README.md","main.py","wheel.js","package.json","plugin.json","dist/index.js",
       "components/downloads-home.js","components/downloads-menu.js","components/downloads-page.js","components/downloads-provider.js","components/shader-snapshot.py")
GLASS=("LICENSE","README.md","theme.json","shared.css","home.css","menus.css","launch.css")
ACCEL=("LICENSE","WORKER-ONLY.md","worker_control.py","compiler_probe.py","safety.py","capabilities.py","diagnostics.py")
def archive(path, entries):
    with zipfile.ZipFile(path,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for name,p in sorted(entries):
            info=zipfile.ZipInfo(name,date_time=(2026,12,23,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED
            info.external_attr=((0o100755 if p.name in ("worker_control.py",) else 0o100644)<<16)
            z.writestr(info,p.read_bytes())
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        assert len(z.namelist())==len(set(z.namelist()))
    return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
    OUTPUT.mkdir(exist_ok=True)
    orbit=list(files(ROOT/"orbit","AuroraOrbit",ORBIT));glass=list(files(ROOT/"glass","Aurora Glass",GLASS));accel=list(files(ROOT,"Aurora Accelerator",ACCEL))
    parts={"Aurora-Orbit-1.1.0-alpha.2.zip":orbit,"Aurora-Glass-1.1.0-alpha.2.zip":glass,"Aurora-Accelerator-2.1.0-alpha.1.zip":accel,
           "Aurora-Suite-1.0.0-alpha.3.zip":orbit+glass+accel+[("README.md",ROOT/"README.md"),("LICENSE",ROOT/"LICENSE")]}
    hashes={name:archive(OUTPUT/name,entries) for name,entries in parts.items()}
    (OUTPUT/"SHA256SUMS.txt").write_text("".join(f"{digest}  {name}\n" for name,digest in hashes.items()))
    print(json.dumps(hashes,indent=2))
if __name__=="__main__":main()
