"""Read-only local Steam shader progress. Reads a bounded log tail and current worker IDs."""
import datetime as dt
import json, os, re, sys, time
from pathlib import Path

STEAM = next((p.parent for p in Path(__file__).resolve().parents if p.name=="homebrew"),Path.home()) / ".local/share/Steam"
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
    summaries={}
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
            counts=summaries.setdefault(app,{"jobs":0,"completed":0,"interrupted":0,"repeat_versions":0,"new_packages":0})
            if prior.get("outcome")=="running" and "history" in prior:counts["interrupted"]+=1
            counts["jobs"]+=1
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
            if kind=="repeat_manifest":counts["repeat_versions"]+=1
            if kind=="new_package":counts["new_packages"]+=1
            last[app]={"history":counts,"appid":app,"percent":None,"updated":timestamp,"started":timestamp,
                       "bucket":bucket,"manifest":manifest,"job_kind":kind,"phase":0,
                       "warnings":0,"previous_warnings":prior.get("warnings",0),"outcome":"running"}
        if m:=REPLAY.search(line):
            app=int(m[1]);current=app
            if last.get(app,{}).get("outcome") in ("completed","interrupted"):last.pop(app)
            d=last.setdefault(app,{"appid":app,"job_kind":"unknown","warnings":0})
            d.update(phase=d.get("phase",0)+1,percent=None,processed=None,total=None,rate=None,
                     updated=timestamp,outcome="running",last_advance=timestamp)
        if m:=PROGRESS.search(line):
            app=int(m[1]);current=app
            d=last.setdefault(app,{"appid":app,"job_kind":"unknown","warnings":0,"phase":1})
            progress=(int(m[2]),int(m[3]))
            previous=d.get("processed")
            if previous is not None and timestamp and d.get("updated"):
                try:
                    seconds=(dt.datetime.fromisoformat(timestamp)-dt.datetime.fromisoformat(d["updated"])).total_seconds()
                    d["rate"]=round((progress[1]-previous)/seconds,1) if 0<seconds<=60 and progress[1]>=previous else None
                except ValueError:d["rate"]=None
            if (d.get("percent"),d.get("processed"))!=progress:
                d["last_advance"]=timestamp
            d.update(percent=max(0,min(100,progress[0])),processed=progress[1],total=int(m[4]),
                     updated=timestamp,outcome="running")
        if "Processing FOZ cache file at " in line:
            match=FILE_APP.search(line)
            file_app=int(match[1]) if match else None
        elif "FOZ underflow" in line or "enough bytes for cache file header" in line:
            if current is not None and file_app==current and current in last:
                last[current]["warnings"]=last[current].get("warnings",0)+1
        if "Processing FOZ cache file at " not in line:file_app=None
        if m:=COMPLETE.search(line):
            app=int(m[1])
            d=last.get(app)
            if d:
                if d.get("outcome")!="completed" and "history" in d:summaries[app]["completed"]+=1
                d.update(outcome="completed",updated=timestamp,percent=100)
                key=(d.get("bucket"),d.get("manifest"))
                if all(v is not None for v in key):completed.setdefault(app,set()).add(key)
            if current==app:current=None
        if m:=END.search(line):
            app=int(m[1])
            if app in last and last[app].get("outcome") not in ("completed","interrupted"):
                if "history" in last[app]:summaries[app]["interrupted"]+=1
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
                out[int(e.name)]=(int(m[1]),int(fields[1]),fields[0],opt(b"--num-threads"),opt(b"--timeout-seconds"),int(fields[11])+int(fields[12]),int(fields[19]))
            except (OSError,ValueError,IndexError):continue
    return out
_cpu_sample=None
def cpu_activity(workers, app, now=None):
    """CPU seconds per wall second, using matching PIDs and process start ticks."""
    global _cpu_sample
    now=time.monotonic() if now is None else now
    current={(pid,w[6]):w[5] for pid,w in workers.items() if w[0]==app}
    old=_cpu_sample
    _cpu_sample=(app,now,current)
    if not old or old[0]!=app or not 0.5<=now-old[1]<=90:return None
    matched=current.keys() & old[2].keys()
    if not matched:return None
    # Incomplete samples cannot establish inactivity when workers changed.
    if current.keys()!=old[2].keys():return None
    delta=sum(max(0,current[k]-old[2][k]) for k in matched)
    return round(delta/os.sysconf("SC_CLK_TCK")/(now-old[1]),2)
def health_status(log_age, advance_age, cores, percent):
    if percent==100:return "finalizing"
    if log_age is None:return "awaiting_log"
    if log_age>=45 or (advance_age is not None and advance_age>=120):
        if cores is None:return "awaiting_sample"
        if cores>=0.1:return "busy_no_progress"
        return "possible_stall"
    return "working"
TRANSFER_MODE=re.compile(r"AppID (\d+) (Shader|App) update changed")
TRANSFER=re.compile(r"AppID (\d+) update started : download \d+/(\d+), store \d+/\d+, reuse \d+/(\d+)")
def shader_transfer(lines, app):
    mode=None; latest=None
    for line in lines:
        if (m:=TRANSFER_MODE.search(line)) and int(m[1])==app:mode=m[2]
        if (m:=TRANSFER.search(line)) and int(m[1])==app:
            if mode=="Shader":
                download,reuse=int(m[2]),int(m[3]);stamp=STAMP.search(line)
                latest={"planned_download_bytes":download,"planned_reuse_bytes":reuse,
                        "reuse_percent":round(100*reuse/(reuse+download)) if reuse+download else None,
                        "time":stamp[1] if stamp else None}
            mode=None
    return latest
def disk_free_gib():
    try:
        st=os.statvfs(STEAM);return round(st.f_bavail*st.f_frsize/(1024**3),1)
    except OSError:return None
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
_parsed={}
def cached_log(path, key, limit, parser):
    try:
        st=path.stat()
        version=(str(path),st.st_ino,st.st_size,st.st_mtime_ns,key)
    except OSError:return None
    if _parsed.get(path,(None,))[0]!=version:
        lines=tail_lines(path,limit)
        _parsed[path]=(version,parser(lines) if lines else None)
    return _parsed[path][1]
def snapshot():
    accel=accelerator_state()
    parsed=cached_log(STEAM/"logs/shader_log.txt",None,524288,status_from_lines)
    if not parsed:return {"state":"unavailable","percent":None,"accelerator":accel}
    current,last=parsed
    workers=active_workers()
    if not workers:
        cpu_activity({},None)
        recent=max(last.values(),key=lambda d:d.get("updated") or "",default=None)
        return {"state":"idle","percent":None,"accelerator":accel,"last_job":recent,
                "last_name":name_for(recent["appid"]) if recent else None}
    ids={w[0] for w in workers.values()}
    app=current if current in ids else next(iter(sorted(ids)))
    data=last.get(app,{})
    if data.get("outcome") in ("completed","interrupted"):data={}
    children=sum(1 for w in workers.values() if w[0]==app and w[1] in workers and w[2] not in ("T","t"))
    master=next((w for pid,w in workers.items() if w[0]==app and w[1] not in workers),None)
    log_age=age_seconds(data.get("updated"));advance_age=age_seconds(data.get("last_advance"))
    cores=cpu_activity(workers,app)
    health=health_status(log_age,advance_age,cores,data.get("percent"))
    return {"state":"compiling","job_kind":data.get("job_kind"),"phase":data.get("phase"),
            "health":health,"cpu_cores":cores,"history":data.get("history"),
            "transfer":cached_log(STEAM/"logs/content_log.txt",app,2097152,lambda rows:shader_transfer(rows,app)),
            "entries_per_second":data.get("rate") if log_age is not None and log_age<=30 else None,
            "disk_free_gib":disk_free_gib(),
            "cache_warnings":data.get("warnings",0),"previous_warnings":data.get("previous_warnings",0),
            "log_age":age_seconds(data.get("updated")),"advance_age":age_seconds(data.get("last_advance")),
            "appid":app,"name":name_for(app),"percent":data.get("percent"),"workers":children,"configured_workers":master[3] if master else None,"timeout":master[4] if master else None,"accelerator":accel,"processed":data.get("processed"),"total":data.get("total"),"updated":data.get("updated")}
if __name__=="__main__":
    print(json.dumps(snapshot(),ensure_ascii=False))


