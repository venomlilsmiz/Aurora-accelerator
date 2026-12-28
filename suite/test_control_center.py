import tempfile
import subprocess
import unittest
from pathlib import Path
from control_center.main import hardware, shortcut_plan, snapshot
from control_center.home_bridge import allowed_ws, VERSION
from build_control_center import build, MEMBERS
import zipfile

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

    def test_home_bridge_rejects_non_loopback_targets(self):
        self.assertTrue(allowed_ws("ws://127.0.0.1:8080/devtools/page/TEST"))
        for url in (None, "ws://localhost:8080/devtools/page/X",
                    "ws://127.0.0.1:8081/devtools/page/X",
                    "ws://127.0.0.1:8080/devtools/browser/X",
                    "ws://user@127.0.0.1:8080/devtools/page/X",
                    "wss://127.0.0.1:8080/devtools/page/X",
                    "ws://127.0.0.1:8080/devtools/page/X?token=1"):
            self.assertFalse(allowed_ws(url))

    def test_home_companion_syntax(self):
        subprocess.run(["node","--check",str(Path(__file__).parent/"control_center/home-center.js")],check=True)

    def test_home_animation_and_bridge_version_match(self):
        js=(Path(__file__).parent/"control_center/home-center.js").read_text()
        self.assertIn("const VERSION="+str(VERSION),js)
        self.assertIn("background:transparent!important",js)
        self.assertNotIn("aurora-veil-in",js)
        self.assertIn("data-aurora-center-handoff",js)
        self.assertIn("prefers-reduced-motion",js)

    def test_module_grid_and_local_preferences(self):
        js=(Path(__file__).parent/"control_center/home-center.js").read_text()
        for token in ('function changeField(', 'function back()', 'navRows.at(-1).push(b)', 'localStorage.setItem', 'data-motion-off', 'suppressUntil', 'fan speed is read-only'):
            self.assertIn(token, js)
        self.assertNotIn('Modules · preview', js)
        self.assertNotIn('previousFocus.focus(', js)

    def test_user_controls_allowlisted_and_led_validation(self):
        from control_center import user_controls as u
        self.assertNotIn("shell",u.COMMANDS)
        self.assertIn("accel_on",u.COMMANDS)
        led=self.sys/"class/leds/ally:rgb:joystick_rings"
        led.mkdir(parents=True)
        for key,value in {"multi_index":"rgb rgb rgb rgb","multi_max_intensity":"16777215 "*4,"max_brightness":"255","brightness":"128","multi_intensity":"0 0 0 0"}.items():
            (led/key).write_text(value)
        self.assertTrue(u.led_details(self.sys)["available"])
        self.assertEqual(u.led_action("led_color_rose",self.sys)["rgb"],[0xff3399]*4)
        self.assertEqual(u.led_action("led_level_25",self.sys)["brightness"],64)
        with self.assertRaises(ValueError): u.led_action("led_level_999",self.sys)
        (led/"multi_index").write_text("red green blue")
        self.assertFalse(u.led_details(self.sys)["available"])

    def test_gaming_sleep_policy(self):
        import os
        game = self.root/"proc"/"123"
        game.mkdir(parents=True)
        (game/"comm").write_text("game.exe")
        (game/"environ").write_bytes(b"SteamAppId=123\0SteamGameId=123\0IGNORED=private\0")
        script=Path(__file__).parent/"control_center/gaming-sleep.mjs"
        js="""
        const {scanGaming,isGameEnvironment,sleepDecision}=await import(process.argv[1]);
        const assert=(v)=>{if(!v)process.exit(1)};
        assert(scanGaming(process.argv[2])===true);
        assert(isGameEnvironment('fossilize_repla','SteamAppId=1\\0SteamGameId=1')===false);
        assert(isGameEnvironment('game','SteamAppId=0\\0SteamGameId=0')===false);
        assert(sleepDecision(true,true) && !sleepDecision(false,true));
        assert(sleepDecision(true,null,true) && !sleepDecision(true,false,true));
        """
        subprocess.run(["node","--input-type=module","-e",js,script.resolve().as_uri(),str(self.root/"proc")],check=True)

    def test_focus_indicator_suppression_is_scoped_and_text_contrast(self):
        js=(Path(__file__).parent/"control_center/home-center.js").read_text()
        self.assertIn("[data-aurora-center-expanded]:not([data-aurora-center-handoff]) ._-5HDHEcJvzI- > .bXqaBMkoZYQ-",js)
        self.assertIn("color:#261334;text-shadow:none",js)
        self.assertIn("rgba(82,43,103,.88)",js)
        self.assertIn("background:none;border:0;box-shadow:none;backdrop-filter:none",js)

    def test_native_ring_transition_keeps_same_cards(self):
        js=(Path(__file__).parent/"control_center/home-center.js").read_text()
        self.assertIn('data-aurora-expanded-card',js)
        self.assertIn('data-aurora-center-returning',js)
        self.assertIn('DOMMatrixReadOnly',js)
        self.assertIn('cleanSlot(slot)',js)
        self.assertIn('coverCount:ringSlots.size',js)
        self.assertNotIn('card.animate(',js)
        self.assertNotIn('el("div","orbit-cover")',js)
        self.assertIn('data-aurora-cover-glass',js)

    def test_home_package_contains_companion(self):
        out=self.root/"preview.zip"
        build(out)
        with zipfile.ZipFile(out) as archive:
            self.assertIsNone(archive.testzip())
            self.assertEqual(sorted(archive.namelist()),sorted("AuroraControlCenter/"+n for n in MEMBERS))
            self.assertIn("AuroraControlCenter/home-center.js",archive.namelist())
            self.assertIn("AuroraControlCenter/home_bridge.py",archive.namelist())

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
