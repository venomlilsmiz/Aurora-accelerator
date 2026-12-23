import os, sys, tempfile, unittest, hashlib, subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import adaptive_engine as a

HW={"fingerprint":"fixture","threads":8,"ram_mib":11000,"gpu":[{"driver":"amdgpu"}],"icds":[]}
class Adaptive(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup);self.home=Path(d.name)
        self.root=a.private_root(self.home);(self.root/"enabled").touch();(self.root/"auto-train").touch()
        self.db=self.home/"steamapps/shadercache/1234/input.foz";self.db.parent.mkdir(parents=True);self.db.write_bytes(b"fake")
        self.args=[str(self.db),"--master-process","--shmem-fd","8","--control-fd","9","--num-threads","6","--timeout-seconds","10","--other","with space"]
        self.req=a.parse_replay(self.args)
    def results(self,total=100,base_time=10,tuned_time=8):
        return [dict(workers=w,timeout=t,baseline=w==6 and t==10,exit=0,stopped=None,seconds=elapsed,compiled=total,skipped=0,cached=0,total=total,clean_crashes=0,dirty_crashes=0)
                for w,t,elapsed in [(6,10,base_time),(6,30,tuned_time),(6,30,tuned_time),(6,10,base_time)]]
    def report(self,results):
        key=a.profile_key(self.req,HW,a.SUPPORTED)
        a.save(self.root/("report-"+key+".json"),dict(appid="1234",compiler=a.SUPPORTED,fingerprint="fixture",baseline=[6,10],results=results))
    def test_unknown_app_detects_and_queues_without_altering(self):
        self.assertEqual(self.req.appid,"1234");self.assertEqual(a.select_args(self.args,self.root,HW,a.SUPPORTED),self.args)
        self.assertEqual(len(list(self.root.glob("request-*"))),1)
        a.select_args(self.args,self.root,HW,a.SUPPORTED)
        self.assertEqual(len(list(self.root.glob("request-*"))),1)
    def test_unknown_compiler_passes(self):
        self.assertEqual(a.select_args(self.args,self.root,HW,"new"),self.args)
        self.assertEqual(list(self.root.glob("request-*")),[])
    def test_disabled_passes(self):
        (self.root/"enabled").unlink()
        self.assertEqual(a.select_args(self.args,self.root,HW,a.SUPPORTED),self.args)
    def test_validated_profile_changes_only_existing_options(self):
        self.report(self.results())
        expect=self.args.copy();expect[9]="30"
        self.assertEqual(a.select_args(self.args,self.root,HW,a.SUPPORTED),expect)
    def test_updated_input_invalidates(self):
        self.report(self.results());self.db.write_bytes(b"new data")
        self.assertEqual(a.select_args(self.args,self.root,HW,a.SUPPORTED),self.args)
    def test_driver_change_invalidates(self):
        self.report(self.results())
        self.assertEqual(a.select_args(self.args,self.root,{**HW,"fingerprint":"different"},a.SUPPORTED),self.args)
    def test_ambiguous_or_mixed_app_rejected(self):
        self.assertIsNone(a.parse_replay(self.args+["--timeout-seconds=10"]))
        self.assertIsNone(a.parse_replay(self.args+["/tmp/steamapps/shadercache/2/b.foz"]))
    def test_repeats_and_consistency_required(self):
        r=self.results();self.assertIsNotNone(a.evidence_winner(r))
        self.assertIsNone(a.evidence_winner(r[:3]))
        r[1]["total"]=101;self.assertIsNone(a.evidence_winner(r))
    def test_no_work_or_nonfinite_measurement_rejected(self):
        r=self.results()
        for item in r:item["compiled"]=0;item["skipped"]=item["total"]
        self.assertIsNone(a.evidence_winner(r))
        r=self.results();r[0]["seconds"]=float("nan")
        self.assertIsNone(a.evidence_winner(r))
        r=self.results();r[1]["compiled"]=101
        self.assertIsNone(a.evidence_winner(r))
    def test_slow_or_crashed_candidate_rejected(self):
        self.assertIsNone(a.evidence_winner(self.results(tuned_time=9.9)))
        r=self.results();r[1]["clean_crashes"]=1
        self.assertIsNone(a.evidence_winner(r))
    def test_incomplete_baseline_candidate_rules(self):
        r=self.results(tuned_time=10)
        for item in (r[0],r[3]):item["compiled"]=50;item["clean_crashes"]=2
        self.assertEqual(a.evidence_winner(r)["criterion"],"more completed work in comparable time")
        r[1]["total"]=90;self.assertIsNone(a.evidence_winner(r))
    def test_budget(self):
        self.assertEqual(a.candidate_settings({**HW,"ram_mib":2500,"threads":4},8,10),[(1,30),(1,60)])
    def test_topology_smt_and_affinity(self):
        root=self.home/"cpu"
        for n in range(4):
            t=root/f"cpu{n}"/"topology";t.mkdir(parents=True)
            (t/"thread_siblings_list").write_text("0,2" if n%2==0 else "1,3")
        top=a.cpu_topology({0,1,2,3},root,"vendor_id : AuthenticAMD\ncpu family : 25\nmodel : 144")
        self.assertEqual(top["physical_cores"],2)
        self.assertEqual(top["vendor"],"AuthenticAMD")
        self.assertEqual(a.cpu_topology({0,1,2},root)["physical_cores"],2)
        self.assertEqual(a.candidate_settings({**HW,"threads":4,"topology":top},6,10),[(2,30),(3,60)])
    def test_hybrid_capacity_and_missing_data(self):
        root=self.home/"cpu"
        for n in range(4):
            base=root/f"cpu{n}";t=base/"topology";t.mkdir(parents=True)
            (t/"thread_siblings_list").write_text(str(n))
            (base/"cpu_capacity").write_text("1024" if n<2 else "512")
        top=a.cpu_topology(set(range(4)),root)
        self.assertEqual(top["fast_cores"],2)
        self.assertEqual(a.candidate_settings({**HW,"threads":4,"topology":top},6,10),[(2,30),(3,60)])
        (root/"cpu0/topology/thread_siblings_list").unlink()
        self.assertIsNone(a.cpu_topology(set(range(4)),root)["physical_cores"])
    def test_cpu_list(self):
        self.assertEqual(a.cpu_list("0-2,5,8-9"),{0,1,2,5,8,9})
        self.assertEqual(a.cpu_list("1-0"),set())
    def test_snapshot_copy_not_original(self):
        d=self.home/"copy";d.mkdir()
        copies=a.snapshot_inputs(self.req,d)
        self.assertEqual(copies[0].read_bytes(),b"fake");self.assertNotEqual(copies[0],self.db)
        self.assertEqual(self.db.read_bytes(),b"fake")
    def test_fake_benchmark_isolated(self):
        fake=self.home/"fake";fake.write_text("#!/bin/sh\necho 'Compile graphics 100 / 100, skipped 0, cached 0'\necho 'Clean crashes 0'\necho 'Dirty crashes 0'\n")
        fake.chmod(0o755)
        work=self.home/"work"
        r=a.benchmark_one(fake,[self.db],work,6,10,True,self.home/"icd",lambda:None,limit=5)
        self.assertEqual(r["compiled"],100);self.assertEqual(r["clean_crashes"],0);self.assertEqual(self.db.read_bytes(),b"fake")
    def test_monitor_never_claims_spin_is_progress(self):
        old={"1":{"start":"2","ticks":10,"parent":"0","state":"S"}}
        new={"1":{"start":"2","ticks":110,"parent":"0","state":"R"}}
        result=a.classify(old,new,1,100)[0];self.assertEqual(result["cpu_pct"],100)
        self.assertIn("not proven",result["classification"])
    def test_idle_steam_does_not_block_training(self):
        for comm in ("steam","steamwebhelper"):
            self.assertTrue(a.process_busy(comm,[b"/home/user/steam"],[],False))
            self.assertFalse(a.process_busy(comm,[b"/home/user/steam"],[],True))
    def test_active_replay_game_or_launch_blocks_training(self):
        for name,args,env in [
            ("fossilize_repla",[b"b"],[]),("python3",[b"/bin/python",b"/home/user/steamapps/common/Game"],[]),
            ("game",[b"/bin/game"],[b"SteamGameId=123"]),("wine64",[b"wine64"],[]),
            ("steam",[b"steam",b"-applaunch",b"123"],[]),("game",[b"game"],[b"STEAM_COMPAT_APP_ID=123"])]:
            self.assertTrue(a.process_busy(name,args,env,True))
        self.assertFalse(a.process_busy("steam",[b"steam"],[b"SteamAppId=0"],True))
    def test_snapshot_cancellation(self):
        d=self.home/"copy";d.mkdir()
        with self.assertRaises(a.TrainingDeferred):
            a.snapshot_inputs(self.req,d,lambda:"production busy")
        self.assertEqual(self.db.read_bytes(),b"fake")
    def test_benchmark_yields_to_steam(self):
        fake=self.home/"fake";fake.write_text("#!/bin/sh\nsleep 10\n");fake.chmod(0o755)
        calls=iter([None,"production busy"])
        result=a.benchmark_one(fake,[self.db],self.home/"work",6,10,True,self.home/"icd",lambda:next(calls,"production busy"),limit=5)
        self.assertEqual(result["stopped"],"production busy")
        self.assertLess(result["seconds"],2)
        self.assertIsNone(a.OWN_BENCHMARK_GROUP)
    def test_cooldown_is_bounded_and_yields(self):
        from unittest.mock import patch
        with patch.object(a,"safety",return_value=None),patch.object(a,"cpu_temperature",return_value=85):
            with self.assertRaisesRegex(a.TrainingDeferred,"cooldown"):
                a.wait_for_headroom(lambda:False,limit=0)
        with patch.object(a,"safety",return_value="production busy"):
            with self.assertRaisesRegex(a.TrainingDeferred,"production busy"):
                a.wait_for_headroom(lambda:False)
    def test_training_guard_default_allows_idle(self):
        from unittest.mock import patch
        with patch.object(a,"steam_busy",return_value=False) as busy:
            self.assertFalse(a.training_busy())
            busy.assert_called_once_with(allow_idle_steam=True)
    def test_installer_lifecycle_and_update_guard(self):
        steam=self.home/"steam";(steam/"ubuntu12_64").mkdir(parents=True)
        binary=steam/"ubuntu12_64/fossilize_replay";stock=b"\x7fELFfake";binary.write_bytes(stock);binary.chmod(0o755)
        i=a.Installer(self.home,steam,busy=lambda:False,expected=hashlib.sha256(stock).hexdigest())
        i.install(auto=True);self.assertEqual(i.orig.read_bytes(),stock);self.assertNotEqual(binary.read_bytes(),stock)
        self.assertIn("restored",i.restore());self.assertEqual(binary.read_bytes(),stock)
        i.install();binary.write_bytes(b"\x7fELFnew");self.assertIn("untouched",i.restore());self.assertEqual(binary.read_bytes(),b"\x7fELFnew")
    def test_installer_refuses_busy_or_unknown(self):
        steam=self.home/"steam";(steam/"ubuntu12_64").mkdir(parents=True)
        binary=steam/"ubuntu12_64/fossilize_replay";binary.write_bytes(b"\x7fELFfake")
        i=a.Installer(self.home,steam,busy=lambda:True)
        with self.assertRaisesRegex(RuntimeError,"Exit Steam"):i.install()
        i.busy=lambda:False
        with self.assertRaisesRegex(RuntimeError,"Unknown"):i.install()
        self.assertFalse(i.orig.exists())
if __name__=="__main__":unittest.main()
