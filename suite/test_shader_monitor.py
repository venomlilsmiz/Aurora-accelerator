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
if __name__=="__main__": unittest.main()
