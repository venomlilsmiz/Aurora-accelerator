import tempfile
from pathlib import Path
import unittest
import zipfile
from install_flow import install_selected, latest_prepared

class InstallFlowTests(unittest.TestCase):
    def test_clean_home_without_decky(self):
        with tempfile.TemporaryDirectory() as tmp:
            h=Path(tmp)
            report=install_selected(["Accelerator","Orbit","Glass"],home=h,confirmed=True)
            self.assertEqual(set(report["components"]),{"Accelerator"})
            self.assertEqual(report["loader_components"],["Orbit","Glass"])
            p=Path(report["loader_packages"])
            self.assertTrue((p/"Aurora Glass Managed/theme.json").is_file())
            with zipfile.ZipFile(next(p.glob("*.zip"))) as z:self.assertIsNone(z.testzip())
            self.assertEqual(latest_prepared(h),(str(p),["Orbit","Glass"]))
            self.assertTrue((p/"ACTIVATION.txt").is_file())
            self.assertFalse((h/"homebrew").exists())
            self.assertFalse((h/".local/share/Steam").exists())
    def test_existing_loader_files_not_touched(self):
        with tempfile.TemporaryDirectory() as tmp:
            h=Path(tmp);p=h/"homebrew/plugins/AuroraOrbit";p.mkdir(parents=True)
            (p/"custom").write_text("keep")
            r=install_selected(["Orbit"],home=h,confirmed=True)
            self.assertEqual(r["components"],{})
            self.assertEqual((p/"custom").read_text(),"keep")
    def test_no_confirmation_no_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            h=Path(tmp)
            with self.assertRaises(ValueError):install_selected(["Glass"],home=h)
            self.assertFalse((h/".local").exists())
