import tempfile
import unittest
from pathlib import Path
from capabilities import inspect, plan

class CapabilityTests(unittest.TestCase):
    def test_unknown_elf_is_not_verified_and_optout_does_not_block(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            compiler = home / ".local/share/Steam/ubuntu12_64/fossilize_replay"
            compiler.parent.mkdir(parents=True)
            compiler.write_bytes(b"\x7fELF arbitrary compiler")
            before = compiler.read_bytes()
            report = inspect(home)
            self.assertEqual(report["compiler"], "unverified_elf")
            self.assertEqual(report["compatibility"], "unverified")
            self.assertNotIn(str(home), str(report))
            for share in (False, True):
                p = plan(report, experimental=True, share_diagnostics=share)
                self.assertEqual(p["mode"], "experimental_rehearsal")
                self.assertEqual(p["live_optimizations"], [])
                self.assertTrue(p["preserve_steam_defaults"])
            self.assertEqual(compiler.read_bytes(), before)
            self.assertEqual(plan(report)["mode"], "safe")
