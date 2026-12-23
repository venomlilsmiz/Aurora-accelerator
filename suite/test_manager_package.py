import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path
from build_manager import build

class ManagerPackageTests(unittest.TestCase):
    def test_portable_archive_reproducible_and_importable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first, second = root / "first.zip", root / "second.zip"
            self.assertEqual(build(first), build(second))
            self.assertEqual(first.read_bytes(), second.read_bytes())
            with self.assertRaises(FileExistsError):
                build(first)
            with zipfile.ZipFile(first) as archive:
                self.assertIsNone(archive.testzip())
                self.assertTrue(all(name.startswith("Aurora Manager/") for name in archive.namelist()))
                self.assertEqual(archive.getinfo("Aurora Manager/launch-manager.sh").external_attr >> 16 & 0o777, 0o755)
                archive.extractall(root)
            manager = root / "Aurora Manager"
            result = subprocess.run(["python3", "-B", "-c",
              "import manager, target_install, managed_live, install_flow, migration_review, worker_control, tempfile; "
              "from preflight import preflight; "
              "assert all(r['checks']['package_verified'] for r in preflight(['Accelerator','Orbit','Glass']).values()); "
              "with_temp=tempfile.TemporaryDirectory(); "
              "w=target_install.TargetRehearsal.create(with_temp.name); "
              "assert len(w.action('install',['Accelerator','Orbit','Glass'])['components'])==3"],
              cwd=manager, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
