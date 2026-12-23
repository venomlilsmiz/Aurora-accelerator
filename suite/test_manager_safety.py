import tempfile
import unittest
from pathlib import Path
from transaction import Transaction
from journal import Journal
from recovery import assess
from ownership import load, save, record_component

class SafetyTests(unittest.TestCase):
    def test_rollback(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "source"
            source.write_text("test")
            with Transaction(root) as tx:
                tx.install_new(source, "copy")
            self.assertFalse((root / "copy").exists())

    def test_existing_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "source"
            source.write_text("new")
            target = root / "copy"
            target.write_text("old")
            with self.assertRaises(FileExistsError):
                with Transaction(root) as tx:
                    tx.install_new(source, "copy")
            self.assertEqual(target.read_text(), "old")

    def test_journal_commit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "source"
            source.write_text("test")
            journal = root / "journal"
            with Transaction(root, journal) as tx:
                tx.install_new(source, "copy")
                tx.commit()
            self.assertEqual(Journal(journal).inspect()["state"], "commit")

    def test_recovery_preserves_existing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            journal = Journal(root / "journal")
            journal.append("begin")
            journal.append("intent", name="copy", digest="unknown")
            (root / "copy").write_text("existing")
            self.assertEqual(assess(root, journal.path)["files"][0]["status"], "conflict")
            self.assertTrue((root / "copy").exists())

    def test_identical_existing_file_not_claimed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "source"
            source.write_text("same")
            target = root / "copy"
            target.write_text("same")
            journal = root / "journal"
            with self.assertRaises(FileExistsError):
                with Transaction(root, journal) as tx:
                    tx.install_new(source, "copy")
            self.assertEqual(target.read_text(), "same")
            self.assertFalse(any(r["event"] == "intent" for r in Journal(journal).inspect()["records"]))

    def test_committed_file_survives_later_exception(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "source"
            source.write_text("test")
            with self.assertRaises(RuntimeError):
                with Transaction(root) as tx:
                    tx.install_new(source, "copy")
                    tx.commit()
                    raise RuntimeError("later error")
            self.assertTrue((root / "copy").exists())

    def test_ownership_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ownership.json"
            data = record_component(load(path), "Glass", "1", {"theme": "digest"})
            save(path, data)
            self.assertEqual(load(path), data)

if __name__ == "__main__":
    unittest.main()
