import unittest
from shader_cache_audit import audit

class CacheAuditTests(unittest.TestCase):
    def test_distinct_versions_not_false_duplicate(self):
        s=["[2026-12-24 20:35:29] [ AppID 1422450 ] Queuing depot manifest 537 (3764105112 bytes) for bucket ID 741.",
           "[2026-12-24 20:35:30] [ AppID 1422450 ] Queuing depot manifest 537 (3764105112 bytes) for bucket ID 741.",
           "[2026-12-24 20:37:23] Committed bucket 741 (AppID 1422450) from 470 to 537.",
           "[2026-12-24 20:40:58] Committed bucket 255 (AppID 1422450) from 515 to 107."]
        r=audit(s,[],1422450)
        self.assertEqual(r["queued_unique_manifests"],1)
        self.assertEqual(r["distinct_commit_versions"],2)
        self.assertEqual(r["repeat_commit_signals"],0)

    def test_repeat_commit_detection(self):
        s=["Committed bucket 741 (AppID 1422450) from 470 to 537.",
           "Committed bucket 741 (AppID 1422450) from 537 to 537.",
           "Committed bucket 741 (AppID 999) from 537 to 537."]
        self.assertEqual(audit(s,[],1422450)["repeat_commit_signals"],1)

    def test_active_and_completed_jobs(self):
        s=["Starting processing job for app 1422450!","Still replaying 1422450 (35%, 29856/43055).",
           "FOZ underflow, file truncated?","[ App ID 1422450 ] fossilize_replay completed, remove from build queue.",
           "Destroyed compile job 1422450.","Starting processing job for app 1422450!",
           "Still replaying 1422450 (50%, 5608/618739)."]
        jobs=audit(s,[],1422450)["replays"]
        self.assertEqual(jobs[0]["outcome"],"completed")
        self.assertEqual(jobs[0]["underflows"],1)
        self.assertEqual(jobs[1]["outcome"],"running_or_unfinished")
        self.assertEqual(jobs[1]["last_progress"]["percent"],50)

    def test_shader_not_game_download(self):
        c=["AppID 1422450 Shader update changed : Running Update,",
           "AppID 1422450 update started : download 0/857478688, store 0/0, reuse 0/2822047269, delta 0/0",
           "AppID 1422450 App update changed : Running Update,",
           "AppID 1422450 update started : download 0/52221536, store 0/0, reuse 0/891560951"]
        r=audit([],c,1422450)
        self.assertEqual(len(r["shader_transfers"]),1)
        self.assertEqual(r["shader_transfers"][0]["planned_reuse_bytes"],2822047269)

    def test_interrupted_job(self):
        r=audit(["Starting processing job for app 1!","Destroyed compile job 1."],[],1)
        self.assertEqual(r["replays"][0]["outcome"],"interrupted")
if __name__=="__main__":unittest.main()
