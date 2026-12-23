import itertools
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import zipfile
from target_install import TargetRehearsal, TARGETS, PENDING
from workspace import PACKAGES, ROOT, hash_bytes
from diagnostics import consent_preview

class TargetTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def test_all_combinations_deployed_to_expected_paths(self):
        for count in range(1, 4):
            for names in itertools.combinations(TARGETS, count):
                t = TargetRehearsal.create(self.root)
                result = t.action("install", names)
                self.assertEqual(set(result["components"]), set(names))
                self.assertEqual(t.action("install", names), result)
                for name, path in TARGETS.items():
                    self.assertEqual((t.root / path).is_dir(), name in names)
                self.assertEqual(t.status()["state"], "ready")

    def test_update_and_remove_keep_backups(self):
        t = TargetRehearsal.create(self.root)
        before = t.action("install", TARGETS)
        packages = self.root / "packages"
        shutil.copytree(ROOT / "packages", packages)
        archive = packages / PACKAGES["Glass"][0]
        with zipfile.ZipFile(archive) as z:
            entries = [(i, z.read(i)) for i in z.infolist()]
        with zipfile.ZipFile(archive, "w") as z:
            for info, data in entries:
                z.writestr(info, data + b"\n" if info.filename.endswith("README.md") else data)
        sums = packages / "SHA256SUMS.txt"
        sums.write_text("".join(f"{hash_bytes(archive.read_bytes())}  {archive.name}\n" if line.endswith("  " + archive.name) else line + "\n" for line in sums.read_text().splitlines()))
        after = t.action("update", ["Glass"], packages)
        self.assertNotEqual(after["components"]["Glass"], before["components"]["Glass"])
        for name in ("Orbit", "Accelerator"):
            self.assertEqual(after["components"][name], before["components"][name])
        glass = t.root / TARGETS["Glass"]
        self.assertEqual(len(list(glass.parent.glob(".aurora-backup-*"))), 1)
        t.action("remove", ["Glass"])
        self.assertFalse(glass.exists())
        self.assertEqual(len(list(glass.parent.glob(".aurora-backup-*"))), 2)

    def test_unmanaged_existing_file_and_symlink_refused(self):
        t = TargetRehearsal.create(self.root)
        orbit = t.root / TARGETS["Orbit"]
        orbit.mkdir()
        (orbit / "README.md").write_text("existing")
        with self.assertRaises(FileExistsError):
            t.action("install", ["Glass", "Orbit"])
        self.assertEqual((orbit / "README.md").read_text(), "existing")
        self.assertFalse((t.root / TARGETS["Glass"]).exists())
        shutil.rmtree(orbit)
        orbit.symlink_to(self.root, target_is_directory=True)
        with self.assertRaises(FileExistsError):
            t.action("install", ["Orbit"])

    def test_modified_or_extra_owned_files_preserved(self):
        t = TargetRehearsal.create(self.root)
        t.action("install", ["Glass"])
        target = t.root / TARGETS["Glass"]
        extra = target / "user-custom.css"
        extra.write_text("custom")
        with self.assertRaises(ValueError):
            t.action("remove", ["Glass"])
        self.assertEqual(extra.read_text(), "custom")

    def test_interrupted_publish_blocks_retry(self):
        t = TargetRehearsal.create(self.root)
        with patch.object(t, "_publish", side_effect=OSError("injected publication failure")):
            with self.assertRaises(OSError):
                t.action("install", ["Orbit"])
        self.assertTrue((t.root / PENDING).exists())
        self.assertTrue((t.root / TARGETS["Orbit"]).is_dir())
        self.assertEqual(t.status()["state"], "manual_review")
        with self.assertRaises(RuntimeError):
            t.action("install", ["Glass"])

    def test_rename_never_overwrites_competing_directory(self):
        t = TargetRehearsal.create(self.root)
        from target_install import rename_exclusive
        def race(src, dst, fd):
            import os
            os.mkdir(dst, dir_fd=fd)
            return rename_exclusive(src, dst, fd)
        with patch("target_install.rename_exclusive", side_effect=race):
            with self.assertRaises(FileExistsError):
                t.action("install", ["Glass"])
        self.assertEqual(list((t.root / TARGETS["Glass"]).iterdir()), [])
        self.assertEqual(t.status()["state"], "manual_review")

    def test_unmarked_home_not_adopted(self):
        with self.assertRaises(FileNotFoundError):
            TargetRehearsal(self.root).action("install", ["Orbit"])
        self.assertEqual(list(self.root.iterdir()), [])

    def test_diagnostics_never_copies_paths_or_free_text(self):
        report = {"platform": "/home/private", "architecture": "x86_64", "compiler": "secret token",
                  "available_logical_cpus": 8, "password": "sensitive", "steam_layout": "native_hint"}
        for consent in (True, False):
            result = consent_preview(report, consent=consent)
            self.assertNotIn("private", str(result))
            self.assertNotIn("secret", str(result))
            self.assertNotIn("sensitive", str(result))
            self.assertFalse(result["uploaded"])
            self.assertEqual(result["consent"], consent)

if __name__ == "__main__":
    unittest.main()
