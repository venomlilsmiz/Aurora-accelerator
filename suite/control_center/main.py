"""Read-only Aurora control center preview; no system writes or input grabbing."""
from pathlib import Path
import re
import importlib.util

def read(path):
    try:
        return Path(path).read_text(encoding="utf-8")[:4096].strip()
    except (OSError, UnicodeError):
        return ""

def number(value):
    try:
        n = int(value)
        return n if n >= 0 else None
    except (TypeError, ValueError):
        return None

def hardware(sys_root=Path("/sys")):
    root = Path(sys_root)
    vendor = read(root / "class/dmi/id/sys_vendor")
    product = read(root / "class/dmi/id/product_name")
    text = (vendor + " " + product).lower()
    if ("asus" in text or "asustek" in text) and ("rog xbox ally" in text or re.search(r"\brc73y[a-z](?:_|\b)", text)):
        family, label = "rog_xbox_ally", "ROG Xbox Ally"
    elif ("asus" in text or "asustek" in text) and ("rog ally" in text or re.search(r"\brc7[12][a-z]?\b", text)):
        family = "rog_ally"
        label = "ROG Ally"
    elif "steam deck" in text or ("valve" in text and any(x in text for x in ("jupiter", "galileo"))):
        family, label = "steam_deck", "Steam Deck"
    elif "lenovo" in text and ("legion go" in text or "83e1" in text):
        family, label = "legion_go", "Legion Go"
    elif "msi" in text and "claw" in text:
        family, label = "msi_claw", "MSI Claw"
    else:
        family, label = "unknown", "Other / unverified handheld"
    return {"family": family, "label": label, "suggested_shortcut": "library" if family == "rog_xbox_ally" else "armoury_crate" if family == "rog_ally" else "choose"}

def shortcut_plan(family, source="choose", gesture="hold", conflict="unknown"):
    if source not in {"choose", "armoury_crate", "library", "custom_button", "button_chord", "keyboard", "decky_only"}:
        raise ValueError("Unknown shortcut")
    if gesture not in {"press", "hold", "double_press"}:
        raise ValueError("Unknown gesture")
    if conflict not in {"unknown", "present", "clear"}:
        raise ValueError("Unknown conflict state")
    if source == "armoury_crate" and family != "rog_ally":
        raise ValueError("Armoury Crate is specific to the ROG Ally preset")
    if source == "library" and family != "rog_xbox_ally":
        raise ValueError("Library is specific to the ROG Xbox Ally preset")
    return {"source": source, "gesture": gesture, "conflict": conflict, "state": "decky_only" if source == "decky_only" else "unverified_plan", "active": False, "requires_input_validation": source != "decky_only", "preserve_existing_mapping": True}

def battery(sys_root):
    base = Path(sys_root) / "class/power_supply"
    batteries = []
    for device in sorted(base.glob("*")):
        if read(device / "type") == "Battery" and read(device / "scope") != "Device":
            cap = number(read(device / "capacity"))
            if cap is not None and cap <= 100:
                batteries.append(cap)
    return batteries[0] if len(batteries) == 1 else None

def memory(proc_root):
    vals = {}
    for line in read(Path(proc_root) / "meminfo").splitlines():
        match = re.fullmatch(r"(MemTotal|MemAvailable):\s+(\d+)\s+kB", line)
        if match:
            vals[match[1]] = int(match[2])
    total, available = vals.get("MemTotal"), vals.get("MemAvailable")
    if not total or available is None or available > total:
        return None
    return round(100 * (total - available) / total)

def temperature(sys_root, driver):
    values = []
    for device in sorted((Path(sys_root) / "class/hwmon").glob("hwmon*")):
        if read(device / "name") != driver:
            continue
        value = number(read(device / "temp1_input"))
        if value is not None and 0 < value < 150000:
            values.append(round(value / 1000, 1))
    return values[0] if len(values) == 1 else None

def snapshot(sys_root=Path("/sys"), proc_root=Path("/proc")):
    return {"hardware": hardware(sys_root), "battery_percent": battery(sys_root),
            "memory_percent": memory(proc_root), "fps": None,
            "gpu_temp": temperature(sys_root, "amdgpu"),
            "cpu_temp": temperature(sys_root, "k10temp"),
            "power_control": "not_validated", "diagnostics_upload": False}

class Plugin:
    async def _main(self):
        self.planned_shortcut = None
        self.home_bridge = None
        try:
            spec = importlib.util.spec_from_file_location("aurora_home_bridge", Path(__file__).with_name("home_bridge.py"))
            bridge = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(bridge)
            self.home_bridge = bridge.HomeBridge(snapshot)
            self.home_bridge.start()
        except (OSError, ImportError, AttributeError, RuntimeError):
            # Decky dashboard still works if the optional home integration is unavailable.
            self.home_bridge = None

    async def status(self):
        return {**snapshot(), "shortcut": getattr(self, "planned_shortcut", None)}

    async def plan_shortcut(self, source="choose", gesture="hold"):
        # DMI is only a hint. No device input is read, remapped or intercepted.
        self.planned_shortcut = shortcut_plan(hardware()["family"], source, gesture)
        return self.planned_shortcut

    async def _unload(self):
        self.planned_shortcut = None
        if getattr(self, "home_bridge", None):
            await self.home_bridge.stop()
            self.home_bridge = None
