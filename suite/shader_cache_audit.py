"""Read-only Steam shader audit. No cache, manifest, process or config writes."""
from pathlib import Path
import argparse
import json
import re
from collections import Counter

MAX_LOG_BYTES = 8 * 1024 * 1024

def log_tail(path):
    with Path(path).open("rb") as f:
        f.seek(0, 2)
        size = f.tell()
        f.seek(max(0, size - MAX_LOG_BYTES))
        if size > MAX_LOG_BYTES:
            f.readline()
        return f.read(MAX_LOG_BYTES).decode("utf-8", errors="replace").splitlines()

def audit(shader_lines, content_lines, appid):
    appid = int(appid)
    if appid <= 0: raise ValueError("Positive app ID required")
    app = str(appid)
    q = re.compile(r"\[\s*AppID "+app+r"\s*\] Queuing depot manifest (\d+) \((\d+) bytes\) for bucket ID (\d+)")
    commit = re.compile(r"Committed bucket (\d+) \(AppID "+app+r"\) from (\d+) to (\d+)")
    starts = re.compile(r"Starting processing job for app "+app+r"!")
    completed = re.compile(r"\[\s*App ID "+app+r"\s*\] fossilize_replay completed")
    destroyed = re.compile(r"Destroyed compile job "+app+r"\.")
    replay = re.compile(r"Still replaying "+app+r" \((\d+)%, (\d+)/(\d+)\)")
    stamp = lambda line: line[1:20] if re.match(r"^\[\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\]", line) else None
    queued, commits, jobs = {}, [], []
    job = None
    # Duplicate queue notifications alone are normal; only a committed manifest
    # provides evidence that the cache was actually replaced.
    for line in shader_lines:
        t=stamp(line)
        if m:=q.search(line):
            manifest,size,bucket=m.groups()
            queued[(bucket,manifest)]={"bucket":bucket,"manifest":manifest,"reported_bytes":int(size)}
        if m:=commit.search(line):
            bucket,old,new=m.groups()
            commits.append({"time":t,"bucket":bucket,"old_manifest":old,"new_manifest":new,
                            "same_manifest":old==new})
        if starts.search(line):
            if job is not None:
                job["outcome"]="superseded";jobs.append(job)
            job={"start":t,"outcome":"running_or_unfinished","underflows":0,"last_progress":None}
        if job is not None:
            if m:=replay.search(line):job["last_progress"]={"percent":int(m[1]),"done":int(m[2]),"total":int(m[3])}
            # Underflow messages have no app ID. Count only as adjacent evidence,
            # not a definitive cache corruption attribution.
            if "FOZ underflow" in line:job["underflows"]+=1
            if completed.search(line):
                job["outcome"]="completed";job["end"]=t;jobs.append(job);job=None
            elif destroyed.search(line):
                job["outcome"]="interrupted";job["end"]=t;jobs.append(job);job=None
    if job is not None:jobs.append(job)

    mode=None; transfers=[]
    change=re.compile(r"AppID "+app+r" (Shader|App) update changed")
    start=re.compile(r"AppID "+app+r" update started : download \d+/(\d+), store \d+/\d+, reuse \d+/(\d+)")
    for line in content_lines:
        if m:=change.search(line):mode=m[1]
        if m:=start.search(line):
            if mode=="Shader":
                transfers.append({"time":stamp(line),"planned_download_bytes":int(m[1]),"planned_reuse_bytes":int(m[2])})
            # Require a fresh explicit classification for the next transfer.
            mode=None
    keys=Counter((x["bucket"],x["new_manifest"]) for x in commits)
    repeated=sum(v-1 for v in keys.values() if v>1)
    repeated+=sum(1 for x in commits if x["same_manifest"] and keys[(x["bucket"],x["new_manifest"])]==1)
    return {"appid":appid,"queued_unique_manifests":len(queued),"commits":commits[-30:],
            "distinct_commit_versions":len(keys),"repeat_commit_signals":repeated,
            "replays":jobs[-30:],"shader_transfers":transfers[-30:],
            "limitations":"Bounded log history; transfer sizes are planned, not measured. New manifests can legitimately require replay; repeated commits are clues, not proof. No cache changes."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("appid",type=int)
    p.add_argument("--steam",type=Path,default=Path.home()/".local/share/Steam")
    args=p.parse_args()
    print(json.dumps(audit(log_tail(args.steam/"logs/shader_log.txt"),
                           log_tail(args.steam/"logs/content_log.txt"),args.appid),indent=2))
if __name__=="__main__":main()
