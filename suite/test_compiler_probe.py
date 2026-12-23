import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import compiler_probe as c

class ProbeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name)
        self.binary = self.home / ".local/share/Steam/ubuntu12_64/fossilize_replay"
        self.binary.parent.mkdir(parents=True)
        self.binary.write_bytes(b"\x7fELF dummy")
        self.sandbox = self.home / "bwrap"
        self.sandbox.write_text("dummy")
        self.sandbox.chmod(0o700)
        self.addCleanup(patch.stopall)
        patch.object(c, "BWRAP", str(self.sandbox)).start()

    def test_safe_default_never_executes(self):
        with patch.object(c, "run_sandbox") as runner:
            self.assertEqual(c.probe(self.home)["mode"], "safe")
            runner.assert_not_called()

    def test_options_detected_not_performance_verified(self):
        def run(command, output):
            self.assertIn("--unshare-all", command)
            self.assertIn("--clearenv", command)
            self.assertNotIn(str(self.home), command)
            output.write_text("--num-threads <count>\n--timeout-seconds\n/home/private secret")
            return 0
        with patch.object(c, "run_sandbox", side_effect=run):
            result = c.probe(self.home, experimental=True)
        self.assertTrue(result["worker_option"])
        self.assertTrue(result["timeout_option"])
        self.assertFalse(result["performance_verified"])
        self.assertEqual(result["live_optimizations"], [])
        self.assertNotIn("secret", str(result))
        self.assertEqual(self.binary.read_bytes(), b"\x7fELF dummy")

    def test_failure_never_falls_back(self):
        with patch.object(c, "run_sandbox", return_value=1) as runner:
            self.assertEqual(c.probe(self.home, experimental=True)["interface"], "sandbox_or_probe_failed")
            runner.assert_called_once()

    def test_unknown_format_and_symlink_refused(self):
        with patch.object(c, "run_sandbox") as runner:
            self.binary.write_text("not ELF")
            self.assertEqual(c.probe(self.home, experimental=True)["interface"], "unsupported_format")
            self.binary.unlink()
            self.binary.symlink_to(self.sandbox)
            self.assertEqual(c.probe(self.home, experimental=True)["interface"], "sandbox_or_probe_failed")
            runner.assert_not_called()

    def test_missing_sandbox(self):
        self.sandbox.unlink()
        self.assertEqual(c.probe(self.home, experimental=True)["interface"], "sandbox_unavailable")

if __name__ == "__main__":
    unittest.main()
