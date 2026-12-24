import tempfile
import subprocess
import unittest
from pathlib import Path
from control_center.main import hardware, shortcut_plan, snapshot

class ControlCenterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.sys = self.root / "sys"
        self.proc = self.root / "proc"

    def put(self, root, name, data):
        p = root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(data)

    def device(self, vendor, product):
        self.put(self.sys, "class/dmi/id/sys_vendor", vendor)
        self.put(self.sys, "class/dmi/id/product_name", product)

    def test_ally_suggests_crate_without_binding(self):
        self.device("ASUSTeK COMPUTER INC.", "ROG Ally RC71L")
        self.assertEqual(hardware(self.sys)["suggested_shortcut"], "armoury_crate")
        p = shortcut_plan("rog_ally", "armoury_crate")
        self.assertFalse(p["active"])
        self.assertTrue(p["preserve_existing_mapping"])

    def test_xbox_ally_uses_library_not_original_crate(self):
        self.device("ASUSTeK COMPUTER INC.", "ROG Xbox Ally RC73YA_RC73YA")
        self.assertEqual(hardware(self.sys)["family"], "rog_xbox_ally")
        self.assertEqual(hardware(self.sys)["suggested_shortcut"], "library")
        self.assertFalse(shortcut_plan("rog_xbox_ally", "library")["active"])
        with self.assertRaises(ValueError):
            shortcut_plan("rog_xbox_ally", "armoury_crate")

    def test_temperatures(self):
        self.put(self.sys, "class/hwmon/hwmon0/name", "amdgpu")
        self.put(self.sys, "class/hwmon/hwmon0/temp1_input", "64200")
        self.put(self.sys, "class/hwmon/hwmon1/name", "k10temp")
        self.put(self.sys, "class/hwmon/hwmon1/temp1_input", "58100")
        state = snapshot(self.sys, self.proc)
        self.assertEqual(state["gpu_temp"], 64.2)
        self.assertEqual(state["cpu_temp"], 58.1)
        self.put(self.sys, "class/hwmon/hwmon2/name", "amdgpu")
        self.put(self.sys, "class/hwmon/hwmon2/temp1_input", "50000")
        self.assertIsNone(snapshot(self.sys, self.proc)["gpu_temp"])

    def test_other_devices_require_choice(self):
        for vendor, product in [("Valve","Jupiter"),("Lenovo","Legion Go"),("OEM","Generic")]:
            self.device(vendor, product)
            self.assertEqual(hardware(self.sys)["suggested_shortcut"], "choose")
            with self.assertRaises(ValueError):
                shortcut_plan(hardware(self.sys)["family"], "armoury_crate")

    def test_conflict_never_activates(self):
        for state in ("clear","unknown","present"):
            plan=shortcut_plan("unknown","button_chord","double_press",state)
            self.assertFalse(plan["active"])
            self.assertTrue(plan["requires_input_validation"])

    def test_decky_only(self):
        self.assertFalse(shortcut_plan("unknown","decky_only")["requires_input_validation"])

    def test_legacy_frontend_uses_steam_react(self):
        script = Path(__file__).parent / "control_center/dist/index.js"
        # The installed Steam Decky legacy context provides SP_REACT, not React.
        js = """
        const vm = require('node:vm'), fs = require('node:fs');
        const createElement = (type, props, ...children) => ({type,props,children});
        const factory = vm.runInNewContext(fs.readFileSync(process.argv[1], 'utf8'),
          { DFL: { definePlugin: cb => cb }, SP_REACT: {createElement} });
        const plugin = factory({});
        if (plugin.title.children[0] !== 'Aurora Control Center' || !plugin.content) process.exit(1);
        """
        subprocess.run(["node","-e",js,str(script)],check=True)

    def test_invalid_input(self):
        for source, gesture in [("bad","hold"),("keyboard","bad")]:
            with self.assertRaises(ValueError):
                shortcut_plan("unknown", source, gesture)

    def test_missing_metrics_not_fabricated(self):
        state=snapshot(self.sys,self.proc)
        for key in ("battery_percent","memory_percent","fps","gpu_temp"):
            self.assertIsNone(state[key])
        self.assertFalse(state["diagnostics_upload"])

    def test_read_only_metrics(self):
        self.put(self.sys,"class/power_supply/BAT0/type","Battery")
        self.put(self.sys,"class/power_supply/BAT0/capacity","73")
        self.put(self.proc,"meminfo","MemTotal: 1000 kB\nMemAvailable: 400 kB\n")
        state=snapshot(self.sys,self.proc)
        self.assertEqual(state["battery_percent"],73)
        self.assertEqual(state["memory_percent"],60)
        self.assertEqual(state["power_control"],"not_validated")

    def test_ambiguous_battery(self):
        for name in ("BAT0","BAT1"):
            self.put(self.sys,f"class/power_supply/{name}/type","Battery")
            self.put(self.sys,f"class/power_supply/{name}/capacity","50")
        self.assertIsNone(snapshot(self.sys,self.proc)["battery_percent"])

if __name__ == "__main__":
    unittest.main()
