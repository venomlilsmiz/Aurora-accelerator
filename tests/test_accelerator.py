import hashlib
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from accelerator import Accelerator, config_tune, WRAPPER

class Lifecycle(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name)
        self.steam = self.home / ".local/share/Steam"
        (self.steam / "ubuntu12_64").mkdir(parents=True)
        self.stock = b"\x7fELFfixture; this is not a real Steam executable"
        self.busy = False
        self.a = Accelerator(self.home, self.steam, hashlib.sha256(self.stock).hexdigest(),
                             busy=lambda: self.busy, cpus=8)
        self.a.binary.write_bytes(self.stock)
        self.a.binary.chmod(0o755)
        self.a.init_root()

    def test_install_enable_disable_restore(self):
        cfg = b"# comment\nunShaderBackgroundProcessingThreads 6\nunknownSetting 42\n"
        self.a.config.write_bytes(cfg)
        self.assertTrue(self.a.install(True)["enabled"])
        self.assertEqual(self.a.original.read_bytes(), self.stock)
        self.assertEqual(self.a.config.read_bytes(), cfg.replace(b"Threads 6", b"Threads 8"))
        self.assertEqual(self.a.binary.read_bytes(), WRAPPER)
        self.assertFalse(self.a.disable()["enabled"])
        self.assertEqual(self.a.config.read_bytes(), cfg)
        self.assertTrue(self.a.enable()["enabled"])
        self.assertFalse(self.a.restore()["installed"])
        self.assertEqual(self.a.binary.read_bytes(), self.stock)
        self.assertEqual(self.a.config.read_bytes(), cfg)
        self.assertFalse(self.a.original.exists())
        self.assertFalse(self.a.state.exists())

    def test_timeout_only_never_touches_cfg(self):
        self.a.config.write_bytes(b"keep all this\n")
        self.a.install()
        self.a.restore()
        self.assertEqual(self.a.config.read_bytes(), b"keep all this\n")

    def test_created_config_removed(self):
        self.a.install(True)
        self.assertTrue(self.a.config.exists())
        self.a.restore()
        self.assertFalse(self.a.config.exists())

    def test_unknown_binary_no_changes(self):
        self.a.binary.write_bytes(b"\x7fELFunknown")
        with self.assertRaisesRegex(RuntimeError, "Unsupported"):
            self.a.install()
        self.assertEqual(self.a.binary.read_bytes(), b"\x7fELFunknown")
        self.assertFalse(self.a.state.exists())

    def test_active_steam_rejected(self):
        self.busy = True
        with self.assertRaisesRegex(RuntimeError, "exit Steam"):
            self.a.install()
        self.assertEqual(self.a.binary.read_bytes(), self.stock)

    def test_updated_binary_not_overwritten(self):
        self.a.install()
        self.a.binary.write_bytes(b"\x7fELFupdated")
        out = self.a.restore()
        self.assertIn("left untouched", out["warning"])
        self.assertEqual(self.a.binary.read_bytes(), b"\x7fELFupdated")
        self.assertEqual(self.a.original.read_bytes(), self.stock)
        self.assertFalse(self.a.marker.exists())

    def test_changed_config_not_overwritten(self):
        self.a.install(True)
        cfg = b"unShaderBackgroundProcessingThreads 8\nother 1\n"
        self.a.config.write_bytes(cfg)
        self.assertIn("left untouched", self.a.restore()["warning"])
        self.assertEqual(self.a.config.read_bytes(), cfg)
        self.assertEqual(self.a.binary.read_bytes(), self.stock)

    def test_corrupt_backup_rejected(self):
        self.a.install()
        self.a.original.write_bytes(b"corrupt")
        with self.assertRaisesRegex(RuntimeError, "integrity"):
            self.a.restore()
        self.assertEqual(self.a.binary.read_bytes(), WRAPPER)
        self.assertFalse(self.a.marker.exists())

    def test_insufficient_cpus(self):
        self.a.cpus = 4
        with self.assertRaisesRegex(RuntimeError, "8 available"):
            self.a.install(True)
        self.assertFalse(self.a.state.exists())

    def test_ambiguous_config(self):
        with self.assertRaises(RuntimeError):
            config_tune(b"unShaderBackgroundProcessingThreads 6\nunShaderBackgroundProcessingThreads 4\n")
        with self.assertRaises(RuntimeError):
            config_tune(b"unShaderBackgroundProcessingThreads invalid\n")

    def test_config_preserves_line_endings(self):
        self.assertEqual(config_tune(b"unShaderBackgroundProcessingThreads 6\r\n"),
                         b"unShaderBackgroundProcessingThreads 8\r\n")

class Wrapper(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name)
        self.marker = self.home / ".local/share/aurora-accelerator-preview/enabled"
        self.marker.parent.mkdir(parents=True)
        self.marker.touch()
        self.wrap = self.home / "fossilize_replay"
        self.wrap.write_bytes(WRAPPER)
        self.wrap.chmod(0o755)
        original = self.home / "fossilize_replay.aurora-preview-original"
        original.write_text("#!/bin/bash\nprintf '%s\\0' \"$@\"\nexit 17\n")
        original.chmod(0o755)
        self.args = ["/home/example/steamapps/shadercache/1422450/test file.foz", "--master-process",
                     "--shmem-fd", "9", "--control-fd", "10", "--timeout-seconds", "10",
                     "--num-threads", "8", "--other", "a b"]

    def forward(self, args):
        r = subprocess.run([str(self.wrap), *args], env={**os.environ, "HOME": str(self.home)},
                           capture_output=True)
        self.assertEqual(r.returncode, 17, r.stderr)
        return r.stdout.decode().strip("\0").split("\0")

    def test_only_timeout_changed(self):
        expected = self.args.copy()
        expected[7] = "60"
        self.assertEqual(self.forward(self.args), expected)

    def test_other_game_passthrough(self):
        args = self.args.copy()
        args[0] = args[0].replace("1422450", "1234")
        self.assertEqual(self.forward(args), args)

    def test_disabled_passthrough(self):
        self.marker.unlink()
        self.assertEqual(self.forward(self.args), self.args)

    def test_nonstock_timeout_passthrough(self):
        args = self.args.copy()
        args[7] = "30"
        self.assertEqual(self.forward(args), args)

    def test_duplicate_timeout_passthrough(self):
        args = self.args + ["--timeout-seconds=30"]
        self.assertEqual(self.forward(args), args)

    def test_non_master_passthrough(self):
        args = [arg for arg in self.args if arg != "--master-process"]
        self.assertEqual(self.forward(args), args)

    def test_bad_fd_passthrough(self):
        args = self.args.copy()
        args[3] = "nonnumeric"
        self.assertEqual(self.forward(args), args)

if __name__ == "__main__":
    unittest.main()
