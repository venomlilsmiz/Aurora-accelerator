"""Read-only local Steam shader progress. Reads a bounded log tail and current worker IDs."""
import datetime as dt
import json, os, re, sys
from pathlib import Path

STEAM = Path(__file__).resolve().parents[4] / ".local/share/Steam"
# During staged tests pass the real Steam directory explicitly.
if __name__ == "__main__" and len(sys.argv) > 2 and sys.argv[1] == "--steam":
    STEAM = Path(sys.argv[2])
START=re.compile(r"Starting processing job for app (\d+)!")
PROGRESS=re.compile(r"Still replaying (\d+) \((\d+)%[,]\s*(\d+)/(\d+)\)")
END=re.compile(r"Destroyed compile job (\d+)")
STAMP=re.compile(r"^\[(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)\]")
CACHE=re.compile(rb"/shadercache/(\d+)/")
def tail_lines(path, limit=524288):
    try:
        with path.open("rb") as f:
            f.seek(0,os.SEEK_END); size=f.tell()
            f.seek(max(0,size-limit))
            raw=f.read(limit)
        lines=raw.decode("utf-8","replace").splitlines()
        return lines if size<=limit else lines[1:]
    except OSError:
        return []
BUCKET=re.compile(r"Processing downloaded cache for AppID (\d+), BucketID (\d+)")
COMMIT=re.compile(r"Committed bucket (\d+) \(AppID (\d+)\) from (\d+) to (\d+)")
REPLAY=re.compile(r"Starting replay of FOZ databases for AppID (\d+)")
COMPLETE=re.compile(r"\[\s*App ID (\d+)\s*\] fossilize_replay completed")
FILE_APP=re.compile(r"/shadercache/(\d+)/")
def status_from_lines(lines):
    current=None
    file_app=None
    last={}
    newest={}
    pending={}
    completed={}
    for line in lines:
        ts=STAMP.search(line); timestamp=ts.group(1) if ts else None
        if m:=COMMIT.search(line):
            bucket,app,old,new=map(int,m.groups())
            newest[(app,bucket)]=new
        if m:=BUCKET.search(line):
            app,bucket=map(int,m.groups())
            pending[app]=(bucket,newest.get((app,bucket)))
        if m:=START.search(line):
            app=int(m[1]);current=app;file_app=None
            prior=last.get(app,{})
            bucket,manifest=pending.pop(app,(None,None))
            key=(bucket,manifest)
            known=all(v is not None for v in key)
            prevkey=(prior.get("bucket"),prior.get("manifest"))
            kind="new_job"
            if known and key in completed.get(app,set()):
                kind="repeat_manifest"
            elif prior and prior.get("outcome")=="completed" and known and all(v is not None for v in prevkey):
                kind="new_package"
            elif prior and prior.get("outcome")!="completed" and known and key==prevkey:
                kind="retry"
            last[app]={"appid":app,"percent":None,"updated":timestamp,"started":timestamp,
                       "bucket":bucket,"manifest":manifest,"job_kind":kind,"phase":0,
                       "warnings":0,"previous_warnings":prior.get("warnings",0),"outcome":"running"}
        if m:=REPLAY.search(line):
            app=int(m[1]);current=app
            d=last.setdefault(app,{"appid":app,"job_kind":"unknown","warnings":0})
            d.update(phase=d.get("phase",0)+1,percent=None,processed=None,total=None,
                     updated=timestamp,outcome="running",last_advance=timestamp)
        if m:=PROGRESS.search(line):
            app=int(m[1]);current=app
            d=last.setdefault(app,{"appid":app,"job_kind":"unknown","warnings":0,"phase":1})
            progress=(int(m[2]),int(m[3]))
            if (d.get("percent"),d.get("processed"))!=progress:
                d["last_advance"]=timestamp
            d.update(percent=max(0,min(100,progress[0])),processed=progress[1],total=int(m[4]),
                     updated=timestamp,outcome="running")
        if "Processing FOZ cache file at " in line:
            match=FILE_APP.search(line)
            file_app=int(match[1]) if match else None
        elif "FOZ underflow" in line:
            if current is not None and file_app==current and current in last:
                last[current]["warnings"]=last[current].get("warnings",0)+1
        if m:=COMPLETE.search(line):
            app=int(m[1])
            d=last.get(app)
            if d:
                d.update(outcome="completed",updated=timestamp,percent=100)
                key=(d.get("bucket"),d.get("manifest"))
                if all(v is not None for v in key):completed.setdefault(app,set()).add(key)
            if current==app:current=None
        if m:=END.search(line):
            app=int(m[1])
            if app in last and last[app].get("outcome")!="completed":
                last[app].update(outcome="interrupted",updated=timestamp)
            if current==app:current=None
    return current,last
def age_seconds(value):
    if not value:return None
    try:return max(0,int((dt.datetime.now()-dt.datetime.fromisoformat(value)).total_seconds()))
    except (ValueError,TypeError):return None
def active_workers():
    out={}
    try: entries=os.scandir("/proc")
    except OSError:return out
    with entries:
        for e in entries:
            if not e.name.isdecimal():continue
            p=Path(e.path)
            try:
                if (p/"comm").read_text().strip() not in ("fossilize_repla","fossilize_replay"):continue
                m=CACHE.search((p/"cmdline").read_bytes())
                if not m:continue
                stat=(p/"stat").read_text();fields=stat[stat.rindex(")")+2:].split()
                if fields[0] in ("Z","X"):continue
                cmd=(p/"cmdline").read_bytes().split(b"\0")
                def opt(name):
                    try:return int(cmd[cmd.index(name)+1])
                    except (ValueError,IndexError):return None
                out[int(e.name)]=(int(m[1]),int(fields[1]),fields[0],opt(b"--num-threads"),opt(b"--timeout-seconds"))
            except (OSError,ValueError,IndexError):continue
    return out
def name_for(app):
    manifest=STEAM/"steamapps"/f"appmanifest_{app}.acf"
    try:
        match=re.search(r'^\s*"name"\s+"([^"\r\n]+)"',manifest.read_text(errors="replace"),re.M)
        if match:return match.group(1)[:140]
    except OSError:pass
    return f"Game {app}"
def accelerator_state():
    # STEAM is ~/.local/share/Steam; use the sibling control folder.
    root=STEAM.parent/"aurora-shader-accelerator"
    try:
        with (STEAM/"ubuntu12_64/fossilize_replay").open("rb") as f:
            head=f.read(256)
            stock=head.startswith(b"\x7fELF")
            old=b"AURORA_SHADER_ACCELERATOR_V1" in head
            adaptive=b"Aurora 2.0 development engine" in head
            installed=old or adaptive or stock
            if adaptive: root=STEAM.parent/"aurora-adaptive-engine"
        enabled=installed and (root/"enabled").is_file()
        if stock:
            cfg=(STEAM/"steam_dev.cfg").read_text()
            enabled=enabled and bool(re.search(r"^\s*unShaderBackgroundProcessingThreads\s+8\s*$",cfg,re.M))
        return {"installed":installed,"enabled":enabled,"mode":"worker-only" if stock else "legacy"}
    except OSError:return {"installed":False,"enabled":False}
def snapshot():
    accel=accelerator_state()
    lines=tail_lines(STEAM/"logs/shader_log.txt")
    if not lines:return {"state":"unavailable","percent":None,"accelerator":accel}
    current,last=status_from_lines(lines)
    workers=active_workers()
    if not workers:
        return {"state":"idle","percent":None,"accelerator":accel,
                "last_job":max(last.values(),key=lambda d:d.get("updated") or "",default=None)}
    ids={app for app,parent,status,threads,deadline in workers.values()}
    app=current if current in ids else next(iter(sorted(ids)))
    data=last.get(app,{})
    children=sum(1 for i,(a,parent,status,threads,deadline) in workers.items() if a==app and parent in workers and status not in ("T","t"))
    master=next((w for pid,w in workers.items() if w[0]==app and w[1] not in workers),None)
    return {"state":"compiling","job_kind":data.get("job_kind"),"phase":data.get("phase"),
            "cache_warnings":data.get("warnings",0),"previous_warnings":data.get("previous_warnings",0),
            "log_age":age_seconds(data.get("updated")),"advance_age":age_seconds(data.get("last_advance")),
            "appid":app,"name":name_for(app),"percent":data.get("percent"),"workers":children,"configured_workers":master[3] if master else None,"timeout":master[4] if master else None,"accelerator":accel,"processed":data.get("processed"),"total":data.get("total"),"updated":data.get("updated")}
if __name__=="__main__":
    print(json.dumps(snapshot(),ensure_ascii=False))


