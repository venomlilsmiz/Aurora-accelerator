"""Prepare third-party loader packages without assuming Decky exists.

Accelerator's package is installed independently. Orbit and Glass are exported
into a new private directory for the user's supported loader workflow; neither
plugin is activated or written into an existing loader directory.
"""
from pathlib import Path
import os
import json
import tempfile

from managed_live import LiveInstaller
from safety import regular_fd
from target_install import write_exclusive, mkdir_private, sync_dir
from workspace import PACKAGES, ROOT, read_package, hash_bytes, select


def install_selected(names, *, confirmed=False, home=None, directory=ROOT/"packages"):
    if not confirmed:
        raise ValueError("Explicit installation consent required")
    names=select(names)
    installer=LiveInstaller(home)
    # Validate every selected distribution before creating any output.
    verified={name:read_package(name,directory) for name in names}
    pending=[name for name in names if name in ("Orbit","Glass")]
    report={"components":{},"loader_packages":None,"loader_components":pending}
    if pending:
        installer._initialize()
        target=Path(tempfile.mkdtemp(prefix="loader-packages-",dir=installer.root))
        for name in pending:
            filename,top,_=PACKAGES[name]
            if name=="Orbit":
                with os.fdopen(regular_fd(Path(directory)/filename),"rb") as stream:
                    data=stream.read()
                if hash_bytes(data)!=verified[name][0]:
                    raise ValueError("Orbit package changed during preparation")
                write_exclusive(target/filename,data)
            else:
                # Separate name avoids clobbering an existing custom theme.
                files=dict(verified["Glass"][1])
                theme=json.loads(files["theme.json"]);theme["name"]="Aurora Glass Managed"
                files["theme.json"]=(json.dumps(theme,sort_keys=True,indent=2)+"\n").encode()
                folder=target/"Aurora Glass Managed"
                folder.mkdir(mode=0o700)
                for relative,data in files.items():
                    mkdir_private(folder,Path(relative).parent)
                    write_exclusive(folder/relative,data)
                for root,_,_ in os.walk(folder,topdown=False):
                    sync_dir(root)
        instructions=["# Aurora Gaming Mode activation","Install Decky Loader in Desktop Mode if not installed: https://github.com/SteamDeckHomebrew/decky-loader"]
        if "Orbit" in pending:
            instructions.append("Orbit: use the supported Decky developer/local plugin installation with the prepared ZIP, then open Aurora Orbit and Enable Orbit. Do not overwrite a custom plugin.")
        if "Glass" in pending:
            instructions.append("Glass: install CSS Loader in the Decky store (https://docs.deckthemes.com/CSSLoader/Install/). Copy Aurora Glass Managed to ~/homebrew/themes without overwriting any theme. Refresh CSS Loader and enable it.")
        write_exclusive(target/"ACTIVATION.txt",("\n\n".join(instructions)+"\n").encode())
        sync_dir(target)
        report["loader_packages"]=str(target)
    if "Accelerator" in names:
        report["components"]=installer.action("install",["Accelerator"],confirmed=True,directory=directory)["components"]
    return report

def latest_prepared(home=None):
    """Find a previous preparation folder for guidance only; never activate."""
    root=(Path.home() if home is None else Path(home))/".local/share/aurora-suite-manager"
    if not root.is_dir() or root.is_symlink():return None,[]
    candidates=[]
    for p in root.glob("loader-packages-*"):
        if p.is_symlink() or not p.is_dir():continue
        if not (p/"ACTIVATION.txt").is_file():continue
        names=[]
        if (p/PACKAGES["Orbit"][0]).is_file():names.append("Orbit")
        if (p/"Aurora Glass Managed/theme.json").is_file():names.append("Glass")
        if names:candidates.append((p.stat().st_mtime_ns,p,names))
    if not candidates:return None,[]
    _,path,names=max(candidates,key=lambda x:x[0])
    return str(path),names
