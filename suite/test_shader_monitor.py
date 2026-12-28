import importlib.util
import pathlib
import unittest
spec=importlib.util.spec_from_file_location("shader_snapshot",pathlib.Path(__file__).parent/"orbit/components/shader-snapshot.py")
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def choose(bucket,old,new):
    return [f"Committed bucket {bucket} (AppID 1422450) from {old} to {new}.",
            f"Processing downloaded cache for AppID 1422450, BucketID {bucket}.",
            "Starting processing job for app 1422450!"]
def done():
    return ["[ App ID 1422450 ] fossilize_replay completed, remove from build queue.","Destroyed compile job 1422450."]
class Monitor(unittest.TestCase):
    def test_separate_packages(self):
        lines=choose(741,1,2)+["Still replaying 1422450 (98%, 42805/43862)."]+done()+choose(255,3,4)+["Still replaying 1422450 (0%, 3702/716162)."]
        current,last=m.status_from_lines(lines)
        self.assertEqual(current,1422450)
        self.assertEqual(last[current]["job_kind"],"new_package")
        self.assertEqual(last[current]["percent"],0)
    def test_repeat_and_retry(self):
        start=choose(741,1,2)
        _,last=m.status_from_lines(start+done()+choose(741,2,2))
        self.assertEqual(last[1422450]["job_kind"],"repeat_manifest")
        _,last=m.status_from_lines(start+["Destroyed compile job 1422450."]+choose(741,2,2))
        self.assertEqual(last[1422450]["job_kind"],"retry")
    def test_phases_and_attributed_warnings(self):
        start=choose(741,1,2)
        lines=start+["Starting replay of FOZ databases for AppID 1422450", "Still replaying 1422450 (98%, 99/100).","Starting replay of FOZ databases for AppID 1422450","FOZ underflow, file truncated?","Processing FOZ cache file at /x/shadercache/999/a.foz","FOZ underflow, file truncated?","Processing FOZ cache file at /x/shadercache/1422450/a.foz","FOZ underflow, file truncated?"]
        _,last=m.status_from_lines(lines)
        self.assertEqual(last[1422450]["phase"],2)
        self.assertIsNone(last[1422450]["percent"])
        self.assertEqual(last[1422450]["warnings"],1)
        current,last=m.status_from_lines(lines+done())
        self.assertIsNone(current)
        self.assertEqual(last[1422450]["outcome"],"completed")
    def test_missing_history_not_false_repeat(self):
        _,last=m.status_from_lines(["Starting processing job for app 1422450!"]+done()+["Starting processing job for app 1422450!"])
        self.assertEqual(last[1422450]["job_kind"],"new_job")
    def test_activity_and_stall_states(self):
        m._cpu_sample=None
        clock=m.os.sysconf("SC_CLK_TCK")
        sample={13:(1422450,1,"R",8,10,clock,201)}
        self.assertIsNone(m.cpu_activity(sample,1422450,100))
        sample[13]=(1422450,1,"R",8,10,clock*6,201)
        self.assertEqual(m.cpu_activity(sample,1422450,105),1.0)
        self.assertEqual(m.health_status(60,130,1.0,96),"busy_no_progress")
        self.assertEqual(m.health_status(60,130,0.0,96),"possible_stall")
        self.assertEqual(m.health_status(60,130,None,96),"awaiting_sample")
        sample[13]=(1422450,1,"R",8,10,clock*7,202)
        self.assertIsNone(m.cpu_activity(sample,1422450,110))
    def test_transfer_reuse_not_game_update(self):
        lines=["AppID 1422450 Shader update changed : Running Update,",
               "AppID 1422450 update started : download 0/356062816, store 0/0, reuse 0/1380855303",
               "AppID 1422450 App update changed : Running Update,",
               "AppID 1422450 update started : download 0/32951008, store 0/0, reuse 0/504059144"]
        self.assertEqual(m.shader_transfer(lines,1422450)["reuse_percent"],80)
    def test_history(self):
        _,last=m.status_from_lines(choose(741,1,2)+done()+choose(255,3,4)+done()+choose(741,2,2))
        self.assertEqual(last[1422450]["history"],{"jobs":3,"completed":2,"interrupted":0,"repeat_versions":1,"new_packages":1})
    def test_count_rate_and_phase_reset(self):
        lines=choose(741,1,2)+["[2026-12-24 20:59:03] Still replaying 1422450 (91%, 32978/57739).","[2026-12-24 20:59:13] Still replaying 1422450 (91%, 33620/58375)."]
        self.assertEqual(m.status_from_lines(lines)[1][1422450]["rate"],64.2)
        lines.append("Starting replay of FOZ databases for AppID 1422450")
        self.assertIsNone(m.status_from_lines(lines)[1][1422450]["rate"])
    def test_log_cache(self):
        import tempfile
        with tempfile.TemporaryDirectory() as root:
            p=pathlib.Path(root)/"log"
            p.write_text("a")
            calls=[]
            def parse(lines):
                calls.append(1)
                return lines
            for i in range(2):self.assertEqual(m.cached_log(p,None,1024,parse),["a"])
            p.write_text("abc")
            self.assertEqual(m.cached_log(p,None,1024,parse),["abc"])
            self.assertEqual(len(calls),2)
if __name__=="__main__": unittest.main()
