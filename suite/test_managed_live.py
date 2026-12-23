import tempfile, unittest
from pathlib import Path
from managed_live import LiveInstaller,TARGETS
from unittest.mock import patch
class LiveTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.home=Path(self.temp.name)
        for name in ("Orbit","Glass"):
            (self.home / TARGETS[name]).parent.mkdir(parents=True)
        self.live=LiveInstaller(self.home)
    def test_explicit_confirmation(self):
        with self.assertRaises(ValueError):self.live.action("install",["Glass"])
        self.assertFalse(self.live.root.exists())
    def test_all_and_remove(self):
        state=self.live.action("install",TARGETS,confirmed=True)
        self.assertEqual(set(state["components"]),set(TARGETS))
        self.assertFalse((self.home/TARGETS["Accelerator"]/"fossilize-wrapper").exists())
        self.assertEqual(self.live.action("install",TARGETS,confirmed=True),state)
        self.live.action("remove",["Glass"],confirmed=True)
        self.assertFalse((self.home/TARGETS["Glass"]).exists())
        self.assertTrue(list(self.live.root.glob("backup-Glass-*")))
        self.assertTrue((self.home/TARGETS["Orbit"]).exists())
    def test_unmanaged_refused_before_selected_install(self):
        (self.home/TARGETS["Orbit"]).mkdir()
        with self.assertRaises(FileExistsError):self.live.action("install",["Glass","Orbit"],confirmed=True)
        self.assertFalse((self.home/TARGETS["Glass"]).exists())
    def test_modified_refused(self):
        self.live.action("install",["Glass"],confirmed=True)
        p=self.home/TARGETS["Glass"]/"README.md";p.write_text("edited")
        with self.assertRaises(ValueError):self.live.action("remove",["Glass"],confirmed=True)
        self.assertEqual(p.read_text(),"edited")
    def test_accelerator_remove_refuses_active_managed_setting(self):
        self.live.action("install",["Accelerator"],confirmed=True)
        with patch("worker_control.WorkerControl.receipt",return_value={"version":1}), patch("worker_control.WorkerControl.status",return_value={"state":"enabled"}):
            with self.assertRaises(ValueError):
                self.live.action("remove",["Accelerator"],confirmed=True)
        self.assertTrue((self.home/TARGETS["Accelerator"]/"worker_control.py").is_file())
    def test_uncertain_publication_blocks_retry(self):
        with patch.object(self.live,"_publish",side_effect=OSError("fault")):
            with self.assertRaises(OSError):self.live.action("install",["Glass"],confirmed=True)
        with self.assertRaises(RuntimeError):self.live.action("install",["Accelerator"],confirmed=True)
