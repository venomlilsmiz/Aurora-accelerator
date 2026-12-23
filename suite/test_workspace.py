import itertools
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import zipfile
from workspace import Workspace, PACKAGES, ROOT, hash_bytes
from transaction import Transaction
from journal import Journal
from safety import private_dir, writer_lock

class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def test_all_seven_combinations_and_idempotence(self):
        for n in range(1, 4):
            for selected in itertools.combinations(PACKAGES, n):
                with self.subTest(selected=selected):
                    w = Workspace.create(self.root)
                    first = w.action("install", selected)
                    self.assertEqual(set(first["components"]), set(selected))
                    self.assertEqual(w.action("install", selected), first)
                    self.assertEqual(w.status(), first)

    def test_independent_update_and_remove_preserves_backup(self):
        w = Workspace.create(self.root)
        first = w.action("install", PACKAGES)
        old = first["components"]["Glass"]
        packages = self.root / "packages"
        shutil.copytree(ROOT / "packages", packages)
        archive = packages / PACKAGES["Glass"][0]
        with zipfile.ZipFile(archive) as original:
            entries = [(i, original.read(i)) for i in original.infolist()]
        with zipfile.ZipFile(archive, "w") as changed:
            for info, contents in entries:
                changed.writestr(info, contents + b"\n" if info.filename.endswith("README.md") else contents)
        sums = packages / "SHA256SUMS.txt"
        sums.write_text("".join(
            f"{hash_bytes(archive.read_bytes())}  {archive.name}\n" if line.endswith("  " + archive.name)
            else line + "\n" for line in sums.read_text().splitlines()))
        updated = w.action("update", ["Glass"], packages)
        self.assertNotEqual(updated["components"]["Glass"], old)
        for other in ("Orbit", "Accelerator"):
            self.assertEqual(updated["components"][other], first["components"][other])
        removed = w.action("remove", ["Glass"])
        self.assertNotIn("Glass", removed["components"])
        self.assertTrue((w.root / old["generation"]).is_dir())

    def test_fault_before_publication_preserves_registry(self):
        w = Workspace.create(self.root)
        first = w.action("install", ["Glass"])
        with patch.object(w, "_publish", side_effect=OSError("injected publication failure")):
            with self.assertRaises(OSError):
                w.action("install", ["Orbit"])
        self.assertEqual(w.status(), first)
        self.assertEqual(len(list(w.root.glob("generation-*"))), 2)

    def test_changed_file_requires_review(self):
        w = Workspace.create(self.root)
        state = w.action("install", ["Glass"])
        path = w.root / state["components"]["Glass"]["generation"] / "README.md"
        path.write_text("user edit")
        with self.assertRaises(ValueError):
            w.action("remove", ["Glass"])
        self.assertEqual(path.read_text(), "user edit")

    def test_refuse_unmarked_and_symlink_root(self):
        with self.assertRaises(FileNotFoundError):
            Workspace(self.root).action("install", ["Glass"])
        self.assertFalse((self.root / ".aurora-writer.lock").exists())
        w = Workspace.create(self.root)
        link = self.root / "link"
        link.symlink_to(w.root, target_is_directory=True)
        with self.assertRaises(OSError):
            Workspace(link).status()

    def test_corrupt_package_and_unknown_component(self):
        w = Workspace.create(self.root)
        packages = self.root / "packages"
        shutil.copytree(ROOT / "packages", packages)
        (packages / PACKAGES["Glass"][0]).write_bytes(b"corrupt")
        with self.assertRaises(ValueError):
            w.action("install", ["Glass"], packages)
        with self.assertRaises(ValueError):
            w.action("install", ["unknown"])
        self.assertEqual(w.status()["components"], {})

    def test_single_writer(self):
        w = Workspace.create(self.root)
        fd = private_dir(w.root)
        try:
            with writer_lock(fd), self.assertRaises(BlockingIOError):
                w.action("install", ["Glass"])
        finally:
            os.close(fd)

    def test_invalid_journal_and_uncertain_commit(self):
        journal = Journal(self.root / "journal")
        journal.path.write_text('{"event":"commit"}\n')
        self.assertEqual(journal.inspect()["state"], "manual_review")
        journal.path.unlink()
        source = self.root / "source"
        source.write_text("new")
        with self.assertRaises(OSError):
            with Transaction(self.root, journal.path) as tx:
                tx.install_new(source, "copy")
                with patch.object(tx.journal, "append", side_effect=OSError("injected commit fsync failure")):
                    tx.commit()
        self.assertEqual((self.root / "copy").read_text(), "new")
        self.assertEqual(journal.inspect()["state"], "unfinished")

    def test_rollback_preserves_replaced_identical_file(self):
        source = self.root / "source"
        source.write_text("same")
        with self.assertRaises(RuntimeError):
            with Transaction(self.root) as tx:
                target = tx.install_new(source, "copy")
                target.unlink()
                target.write_text("same")
        self.assertEqual(target.read_text(), "same")

if __name__ == "__main__":
    unittest.main()
