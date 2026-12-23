import tempfile
import unittest
from pathlib import Path
from migration_review import review, LEGACY
from workspace import read_package

class MigrationTests(unittest.TestCase):
    def test_reports_custom_changes_without_adoption(self):
        with tempfile.TemporaryDirectory() as tmp:
            home=Path(tmp)
            self.assertEqual(review("Glass", home)["state"],"not_installed")
            target=home/LEGACY["Glass"]
            target.mkdir(parents=True)
            _,files=read_package("Glass")
            for name,data in files.items():
                p=target/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
            self.assertEqual(review("Glass",home)["identical"],len(files))
            (target/"home.css").write_text("custom")
            (target/"private-extra.json").write_text("do not read")
            (target/"launch.css").unlink()
            (target/"unsafe").symlink_to("/dev/zero")
            r=review("Glass",home)
            self.assertEqual((r["changed"],r["extra"],r["missing"],r["unsafe"]),(1,1,1,1))
            self.assertEqual(r["state"],"preserve_existing")
            self.assertEqual((target/"home.css").read_text(),"custom")
            self.assertNotIn("private-extra",str(r))
    def test_symlink_parent_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            home=Path(tmp)
            (home/"homebrew").symlink_to("/tmp")
            self.assertEqual(review("Orbit",home)["state"],"manual_review")
