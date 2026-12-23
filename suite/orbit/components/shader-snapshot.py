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
def tail_lines(path, limit=196608):
    try:
        with path.open("rb") as f:
            f.seek(0,os.SEEK_END); size=f.tell()
            f.seek(max(0,size-limit))
            raw=f.read(limit)
        lines=raw.decode("utf-8","replace").splitlines()
        return lines if size<=limit else lines[1:]
    except OSError:
        return []
def status_from_lines(lines):
    current=None
    last={}
    for line in lines:
        ts=STAMP.search(line); timestamp=ts.group(1) if ts else None
        m=START.search(line)
        if m:
            current=int(m[1]);last[current]={"appid":current,"percent":None,"updated":timestamp}
        m=PROGRESS.search(line)
        if m:
            app=int(m[1]);current=app
            last[app]={"appid":app,"percent":max(0,min(100,int(m[2]))),"processed":int(m[3]),"total":int(m[4]),"updated":timestamp}
        m=END.search(line)
        if m and current==int(m[1]):
            current=None
    return current,last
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
            old=b"AURORA_SHADER_ACCELERATOR_V1" in head
            adaptive=b"Aurora 2.0 development engine" in head
            installed=old or adaptive
            if adaptive: root=STEAM.parent/"aurora-adaptive-engine"
        enabled=installed and (root/"enabled").is_file()
        return {"installed":installed,"enabled":enabled}
    except OSError:return {"installed":False,"enabled":False}
def snapshot():
    accel=accelerator_state()
    lines=tail_lines(STEAM/"logs/shader_log.txt")
    if not lines:return {"state":"unavailable","percent":None,"accelerator":accel}
    current,last=status_from_lines(lines)
    workers=active_workers()
    if not workers:
        return {"state":"idle","percent":None,"accelerator":accel}
    ids={app for app,parent,status,threads,deadline in workers.values()}
    app=current if current in ids else next(iter(sorted(ids)))
    data=last.get(app,{})
    children=sum(1 for i,(a,parent,status,threads,deadline) in workers.items() if a==app and parent in workers and status not in ("T","t"))
    master=next((w for pid,w in workers.items() if w[0]==app and w[1] not in workers),None)
    return {"state":"compiling","appid":app,"name":name_for(app),"percent":data.get("percent"),"workers":children,"configured_workers":master[3] if master else None,"timeout":master[4] if master else None,"accelerator":accel,"processed":data.get("processed"),"total":data.get("total"),"updated":data.get("updated")}
if __name__=="__main__":
    print(json.dumps(snapshot(),ensure_ascii=False))

