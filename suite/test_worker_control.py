import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from worker_control import WorkerControl, KEY

class WorkerTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.home=Path(self.tmp.name)
        self.steam=self.home/'.local/share/Steam'
        self.binary=self.steam/'ubuntu12_64/fossilize_replay'
        self.binary.parent.mkdir(parents=True)
        self.stock=b'\x7fELFstock test'; self.binary.write_bytes(self.stock)
        self.cfg=self.steam/'steam_dev.cfg'
        self.control=WorkerControl(self.home,busy=lambda:False,cpus=8,fingerprint=hashlib.sha256(self.stock).hexdigest())
    def change(self,action,**kw):
        with patch('worker_control.os.geteuid',return_value=1000):
            return self.control.action(action,confirmed=True,**kw)
    def test_existing_configuration_roundtrip(self):
        before=b'otherOption 2\r\n';self.cfg.write_bytes(before)
        self.assertEqual(self.change('enable')['state'],'enabled')
        self.assertEqual(self.cfg.read_bytes(),before+KEY+b' 8\r\n')
        self.assertEqual(self.change('disable')['state'],'disabled')
        self.assertEqual(self.cfg.read_bytes(),before)
        self.assertEqual(self.binary.read_bytes(),self.stock)
        self.assertEqual(self.change('enable')['state'],'enabled')
    def test_missing_config_restored(self):
        self.change('enable');self.change('disable');self.assertFalse(self.cfg.exists())
    def test_existing_directive_not_adopted(self):
        self.cfg.write_bytes(KEY+b' 8\n')
        self.assertEqual(self.control.status()['state'],'unmanaged')
        with self.assertRaises(ValueError):self.change('enable')
        self.assertFalse(self.control.state.exists())
    def test_unknown_compiler_and_running_steam(self):
        self.binary.write_bytes(b'\x7fELFupdated')
        with self.assertRaises(ValueError):self.change('enable')
        self.binary.write_bytes(self.stock);self.control.busy=lambda:True
        with self.assertRaises(ValueError):self.change('enable')
        self.assertFalse(self.cfg.exists())
    def test_external_edit_refused(self):
        self.change('enable');self.cfg.write_bytes(b'external')
        with self.assertRaises(ValueError):self.change('disable')
        self.assertEqual(self.cfg.read_bytes(),b'external')
    def test_interrupted_change_can_retry(self):
        import worker_control
        original=worker_control.publish
        def fail(path,*args):
            if path==self.cfg:raise OSError('simulated crash')
            return original(path,*args)
        with patch('worker_control.publish',side_effect=fail):
            with self.assertRaises(OSError):self.change('enable')
        self.assertEqual(self.control.status()['state'],'disabled')
        self.assertEqual(self.change('enable')['state'],'enabled')
    def test_symlink_config_refused(self):
        victim=self.home/'other';victim.write_bytes(b'unchanged')
        self.cfg.symlink_to(victim)
        with self.assertRaises(OSError):self.change('enable')
        self.assertEqual(victim.read_bytes(),b'unchanged')
