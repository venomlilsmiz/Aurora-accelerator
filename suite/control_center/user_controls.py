"""Unprivileged, fixed-operation Home controls. Never run as root."""
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
try:
    from .main import snapshot, read
except ImportError:
    from main import snapshot, read

COLORS = {"rose": 0xff3399, "violet": 0xa855ff, "cyan": 0x22d3ee, "white": 0xffffff, "off": 0}
LEVELS = {"0": 0, "25": 64, "50": 128, "75": 191, "100": 255}
COMMANDS = {"accel_on", "accel_off"} | {"led_color_"+k for k in COLORS} | {"led_level_"+k for k in LEVELS}

def owned_file(path):
    try:
        st = path.lstat()
        return stat.S_ISREG(st.st_mode) and st.st_uid == os.getuid() and not st.st_mode & 0o022
    except OSError:
        return False

def accelerator(home=None, action="status"):
    home = Path.home() if home is None else Path(home)
    legacy = home / ".local/share/aurora-shader-accelerator/control.py"
    stock = home / ".local/share/aurora-suite/Accelerator/worker_control.py"
    if owned_file(legacy):
        command = {"status":"status","accel_on":"enable","accel_off":"disable"}.get(action)
        if not command:
            raise ValueError("Invalid accelerator operation")
        result = subprocess.run([sys.executable, str(legacy), command], text=True, capture_output=True, timeout=12)
        data = json.loads(result.stdout)
        if result.returncode or "error" in data:
            raise RuntimeError(str(data.get("error","Accelerator operation failed"))[:180])
        return {"available": bool(data.get("installed")), "enabled":bool(data.get("enabled")),
                "workers":data.get("workers"), "busy":bool(data.get("production_replay_active")),
                "runtime_updated":data.get("runtime_setting_updated"), "live_control":bool(data.get("installed"))}
    if owned_file(stock):
        if action != "status":
            raise RuntimeError("This Accelerator requires Steam to be fully closed before changing workers.")
        result = subprocess.run([sys.executable,str(stock),"status"],text=True,capture_output=True,timeout=5)
        if result.returncode:
            return {"available":False,"message":"Worker configuration requires review"}
        data=json.loads(result.stdout)
        return {"available":True,"enabled":data.get("state")=="enabled","workers":data.get("workers"),
                "live_control":False,"message":"Exit Steam to change this worker-only installation."}
    return {"available":False,"message":"No supported Accelerator backend found"}

def led_details(root=Path("/sys")):
    p=Path(root)/"class/leds/ally:rgb:joystick_rings"
    try:
        if (p/"multi_index").read_text().split()!=["rgb"]*4 or (p/"multi_max_intensity").read_text().split()!=["16777215"]*4 or int((p/"max_brightness").read_text())!=255:
            return {"available":False}
        level=int((p/"brightness").read_text())
        rgb=[int(n) for n in (p/"multi_intensity").read_text().split()]
        if not 0<=level<=255 or len(rgb)!=4 or any(not 0<=n<=0xffffff for n in rgb):
            return {"available":False}
        return {"available":True,"writable":os.access(p/"brightness",os.W_OK) and os.access(p/"multi_intensity",os.W_OK),
                "brightness":level,"percent":round(level*100/255),"rgb":rgb}
    except (OSError,ValueError):
        return {"available":False}

def led_action(action, root=Path("/sys")):
    d=led_details(root)
    if not d.get("writable"):
        raise RuntimeError("No writable, validated RGB joystick ring interface")
    p=Path(root)/"class/leds/ally:rgb:joystick_rings"
    if action.startswith("led_color_") and action[10:] in COLORS:
        value=COLORS[action[10:]]
        (p/"multi_intensity").write_text(" ".join([str(value)]*4)+"\n")
        updated=led_details(root)
        if updated.get("rgb")!=[value]*4:
            raise RuntimeError("LED color was not confirmed by the driver")
    elif action.startswith("led_level_") and action[10:] in LEVELS:
        value=LEVELS[action[10:]]
        (p/"brightness").write_text(str(value)+"\n")
        updated=led_details(root)
        if updated.get("brightness")!=value:
            raise RuntimeError("LED brightness was not confirmed by the driver")
    else:
        raise ValueError("Invalid LED operation")
    return updated

def fans(root=Path("/sys")):
    output=[]
    for h in sorted((Path(root)/"class/hwmon").glob("hwmon*")):
        if read(h/"name") not in {"asus","asus_custom_fan_curve","asus_wmi","asus-nb-wmi"}:
            continue
        for f in sorted(h.glob("fan[1-9]_input")):
            try:
                n=int(f.read_text())
                if 0<=n<=20000: output.append(n)
            except (OSError,ValueError): pass
    return output[:4]

def boot_info(root=Path("/")):
    root=Path(root)
    entries=[]
    for file in sorted((root/"boot/loader/entries").glob("*.conf"))[:8]:
        for line in read(file).splitlines():
            if line.startswith("title "):
                entries.append(line[6:][:90])
                break
    config=read(root/"etc/default/grub")
    timeout=next((line.split("=",1)[1].strip().strip('"') for line in config.splitlines() if line.startswith("GRUB_TIMEOUT=")),None)
    return {"uefi":(root/"sys/firmware/efi").is_dir(),"entries":entries,"timeout":timeout,
            "editable":False,"message":"GRUB changes require an administrator and a verified recovery path"}

def benchmark_history(home=None):
    home=Path.home() if home is None else Path(home)
    root=home/".local/share/aurora-shader-accelerator"
    try:
        candidates=sorted(root.glob("benchmark-*/results.json"),key=lambda f:f.stat().st_mtime,reverse=True)
        for file in candidates[:8]:
            if not owned_file(file) or file.stat().st_size>65536:
                continue
            rows=json.loads(file.read_text())
            if not isinstance(rows,list): continue
            selected=[]
            for row in rows:
                if not isinstance(row,dict) or row.get("name") not in {"stock","eight-workers"}: continue
                if type(row.get("seconds")) not in (int,float) or type(row.get("compiled")) is not int: continue
                if 0<row["seconds"]<86400 and row["compiled"]>=0:
                    selected.append({"name":row["name"],"seconds":round(row["seconds"],2),"compiled":row["compiled"]})
            if selected: return selected
    except (OSError,ValueError,TypeError): pass
    return []

def get_state():
    data=snapshot()
    try: a=accelerator()
    except (OSError,RuntimeError,ValueError,subprocess.SubprocessError):
        a={"available":False,"message":"Accelerator status could not be verified"}
    data.update(accelerator=a,led=led_details(),fans=fans(),boot=boot_info(),benchmark=benchmark_history(),user_bridge=True)
    return data

def main():
    if os.geteuid()==0: raise RuntimeError("User controls must not run as root")
    action=sys.argv[1] if len(sys.argv)==2 else "status"
    if action=="status": return get_state()
    if action not in COMMANDS: raise ValueError("Operation not allowed")
    if action.startswith("accel_"):
        result=accelerator(action=action)
        if result.get("enabled")!=(action=="accel_on"):
            raise RuntimeError("Accelerator setting not confirmed")
        message="Worker setting applied" if result.get("runtime_updated") else "Saved; Steam restart may be needed"
    else:
        led_action(action)
        message="LED setting confirmed by driver"
    return {"ok":True,"message":message,"data":get_state()}

if __name__=="__main__":
    try: print(json.dumps(main(),allow_nan=False))
    except Exception as error:
        print(json.dumps({"ok":False,"message":str(error)[:180]}))
        sys.exit(1)
